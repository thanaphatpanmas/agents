// Annotated captures for the screenshot skill. capture.py fills in the placeholders and runs it.
async page => {
  const OUT = '__OUT__';
  const SIDE = '__SIDE__'; // before | after
  const BASE_URL = '__BASE_URL__';
  const RED = '#d32f2f';
  const LOADING = '[role=progressbar]:not([aria-valuenow]), [aria-busy=true], [class*=skeleton i]';
  const captured = [];
  const problems = [];

  const settle = async (report) => {
    // Pages with a live connection never go idle, so running out of time here is fine
    await page.waitForLoadState('networkidle', { timeout: 5000 }).catch(() => {});
    await page.locator(LOADING).filter({ visible: true }).first().waitFor({ state: 'hidden', timeout: 10000 })
      .catch(() => report('still loading after 10 s'));
    await page.evaluate(() => document.fonts.ready.then(() => true));
    await page.waitForTimeout(300); // let short transitions finish
  };

  const open = async (path) => {
    await page.goto(BASE_URL + path, { waitUntil: 'load' });
    await settle((message) => problems.push(`${path}: ${message}`));
  };

  // A mark measured while its dialog still slides in would put the ring in the wrong place
  const waitUntilStill = async ({ loc }) => {
    const first = loc.filter({ visible: true }).first();
    await first.waitFor({ timeout: 5000 });
    await (await first.elementHandle()).waitForElementState('stable', { timeout: 5000 });
  };

  // Every visible match of a mark: its place in the picture, how much of it shows, what covers it
  const locate = async ({ loc, fit }) => {
    const matches = loc.filter({ visible: true });
    if (!(await matches.count())) return [];
    const boxes = await matches.evaluateAll(async (elements, fitText) => {
      const shown = new Map();
      await new Promise((done) => {
        const observer = new IntersectionObserver((entries) => {
          entries.forEach((entry) => shown.set(entry.target, entry.intersectionRatio));
          observer.disconnect();
          done();
        });
        elements.forEach((element) => observer.observe(element));
      });
      return elements.map((element) => {
        const own = element.getBoundingClientRect();
        const text = document.createRange();
        text.selectNodeContents(element);
        const { x, y, width, height } = fitText ? text.getBoundingClientRect() : own;
        const top = element.getRootNode().elementFromPoint(x + width / 2, y + height / 2);
        const covered = !!top && !element.contains(top) && !top.contains(element);
        return { x, y, width, height, ownX: own.x, ownY: own.y, shown: shown.get(element), covered };
      });
    }, !!fit);
    // Inside an iframe, element positions start at the iframe's corner, not the picture's
    const first = await matches.first().boundingBox();
    const [shiftX, shiftY] = [first.x - boxes[0].ownX, first.y - boxes[0].ownY];
    return boxes.map((box) => ({ ...box, x: box.x + shiftX, y: box.y + shiftY }));
  };

  const bringIntoView = async (marks) => {
    for (const [index, mark] of marks.entries()) {
      const [first] = await locate(mark);
      if (!first || (first.shown === 1 && !first.covered)) continue;
      // Later marks move the page as little as possible, to keep the earlier ones in the picture
      await mark.loc.filter({ visible: true }).first().evaluate(
        (element, block) => element.scrollIntoView({ block, inline: 'nearest', behavior: 'instant' }),
        index === 0 ? 'center' : 'nearest',
      );
    }
  };

  // Rings, notes and the caption bar are drawn over the finished picture on a blank page, so the
  // app's own page, its open dialogs and its layout stay untouched
  const annotate = async (path, png, size, rings, caption) => {
    const sheet = await page.context().newPage();
    try {
      await sheet.setViewportSize(size);
      await sheet.setContent(`<!doctype html><meta name="viewport" content="width=device-width"><style>
        body { margin: 0; font: 600 14px/1.4 system-ui, sans-serif; color: #fff }
        #picture { position: relative; overflow: hidden; width: ${size.width}px; height: ${size.height}px }
        img { display: block; width: 100% }
        .ring, .note { position: absolute; box-sizing: border-box; box-shadow: 0 0 0 1px #fff }
        .ring { border: 3px solid ${RED}; border-radius: 6px }
        .note { background: ${RED}; border-radius: 4px; padding: 3px 9px; max-width: min(320px, 90%) }
        .number { position: absolute; min-width: 18px; border-radius: 9px;
          background: ${RED}; box-shadow: 0 0 0 1px #fff; font-size: 12px; line-height: 18px; text-align: center }
        .below { color: ${RED}; padding: 6px 16px; border-top: 1px solid #ddd }
        .bar { background: ${RED}; font-size: 18px; padding: 12px 16px }
      </style><div id="picture"><img src="data:image/png;base64,${png.toString('base64')}"></div>`);
      await sheet.evaluate(async ({ rings, caption, size }) => {
        const picture = document.getElementById('picture');
        const image = picture.firstChild;
        await image.decode();
        const canvas = Object.assign(document.createElement('canvas'), size);
        const pixels = canvas.getContext('2d', { willReadFrequently: true });
        pixels.drawImage(image, 0, 0, size.width, size.height);

        const add = (parent, className, text = '') => {
          const element = Object.assign(document.createElement('div'), { className, textContent: text });
          parent.append(element);
          return element;
        };
        const place = (element, { x, y, width, height }) => Object.assign(element.style, {
          left: `${x}px`, top: `${y}px`, width: `${width}px`, height: `${height}px`,
        });
        // Share of sharp edges in and just around a spot: text and icons have many, a background or gradient none
        const content = ({ x, y, width, height }) => {
          const [columns, rows] = [width + 6, height + 6];
          const { data } = pixels.getImageData(x - 3, y - 3, columns, rows);
          const differs = (a, b) =>
            Math.abs(data[a] - data[b]) + Math.abs(data[a + 1] - data[b + 1]) + Math.abs(data[a + 2] - data[b + 2]) > 60;
          let edges = 0;
          for (let row = 0; row < rows - 1; row++) {
            for (let column = 0; column < columns - 1; column++) {
              const at = (row * columns + column) * 4;
              if (differs(at, at + 4) || differs(at, at + columns * 4)) edges++;
            }
          }
          return edges / (columns * rows);
        };
        const overlap = (a, b) =>
          a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;

        const taken = rings.map(({ x, y, width, height }) => {
          const left = Math.max(1, x - 5);
          const top = Math.max(1, y - 5);
          return {
            x: left, y: top,
            width: Math.min(size.width - 1, x + width + 5) - left,
            height: Math.min(size.height - 1, y + height + 5) - top,
          };
        });
        taken.forEach((ring) => place(add(picture, 'ring'), ring));
        const addNumber = (ring, number) => Object.assign(add(picture, 'number', number).style, {
          left: `${Math.max(1, ring.x - 11)}px`, top: `${Math.max(1, ring.y - 11)}px`,
        });

        rings.forEach(({ number, note }, index) => {
          if (!note) return addNumber(taken[index], number);
          const label = add(picture, 'note', `${number}. ${note}`);
          const box = label.getBoundingClientRect();
          const [width, height] = [Math.ceil(box.width), Math.ceil(box.height)];
          const ring = taken[index];
          const [right, bottom] = [ring.x + ring.width, ring.y + ring.height];
          const middleX = ring.x + (ring.width - width) / 2;
          const middleY = ring.y + (ring.height - height) / 2;
          const spots = [8, 40, 80, 120].flatMap((gap) => [
            [right + gap, middleY], [right + gap, ring.y],
            [ring.x, bottom + gap], [right - width, bottom + gap], [middleX, bottom + gap],
            [ring.x, ring.y - gap - height], [right - width, ring.y - gap - height], [middleX, ring.y - gap - height],
            [ring.x - gap - width, middleY], [ring.x - gap - width, ring.y],
          ].map(([x, y]) => ({ x: Math.round(x), y: Math.round(y), width, height, gap })))
            .filter(({ x, y }) => x >= 4 && y >= 4 && x + width <= size.width - 4 && y + height <= size.height - 4);
          const free = spots.find((spot) => content(spot) < 0.004 && !taken.some((other) => overlap(spot, other)));
          if (free) {
            place(label, free);
            taken.push(free);
          } else {
            label.className = 'below'; // no empty spot nearby: under the picture rather than over its content
            document.body.append(label);
          }
          if (!free || free.gap > 8) addNumber(ring, number);
        });
        if (caption) add(document.body, 'bar', caption);
      }, { rings, caption, size });
      await sheet.screenshot({ path, fullPage: true });
    } finally {
      await sheet.close();
    }
  };

  const capture = async (kind, name, file, { caption, marks = [], full = false } = {}) => {
    const issues = []; // kept with the image too, so the gallery can label it
    const report = (message) => {
      issues.push(message);
      problems.push(`${file}: ${message}`);
    };
    await settle(report);
    await Promise.all(marks.map((mark) => waitUntilStill(mark).catch(() => {}))); // a missing mark is reported below
    if (full) await page.evaluate(() => scrollTo({ top: 0, behavior: 'instant' }));
    else await bringIntoView(marks);
    const size = await page.evaluate((whole) => whole
      ? { width: document.documentElement.clientWidth, height: document.documentElement.scrollHeight }
      : { width: innerWidth, height: innerHeight }, full);
    if (size.height > 4000) report(`${size.height}px tall, too long to read; split it into screens`);

    const rings = [];
    for (const [index, mark] of marks.entries()) {
      const label = `${index + 1}. ${mark.note}`;
      const boxes = await locate(mark);
      const inPicture = boxes.filter((box) => full || box.shown > 0);
      if (!boxes.length) report(`"${label}" matched nothing`);
      else if (!inPicture.length) report(`"${label}" is outside the picture; give it its own shot`);
      else if (!full && inPicture[0].covered) report(`"${label}" is covered by something`);
      else if (!full && inPicture[0].shown < 0.5) report(`"${label}" is mostly cut off`);
      inPicture.forEach((box, match) => rings.push({ ...box, number: index + 1, note: match === 0 ? mark.note : '' }));
    }
    const png = await page.screenshot({ fullPage: full, animations: 'disabled' });
    await annotate(`${OUT}/${file}.png`, png, size, rings, caption);
    captured.push({
      file: `${file}.png`, kind, name, caption: caption || '', viewport: page.viewportSize(), rings: rings.length,
      problems: issues,
    });
  };

  // One image: rings, notes and the red caption bar. Shows new behaviour, so the before run skips it
  const shot = async (name, options) => SIDE === 'after' && capture('shot', name, name, options);
  // One side of a before/after pair: same rings on both runs, no bar (compare.py adds it)
  const pair = async (name, options) => capture('pair', name, `${SIDE}/${name}`, options);

  try {
    // __STEPS__
  } catch (error) {
    problems.push(`stopped early: ${error.message.split('\n')[0]}`);
  }
  return { captured, problems };
}
