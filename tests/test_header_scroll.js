const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

for (const file of ['themes/LoveIt/src/js/theme.js', 'themes/LoveIt/assets/js/theme.js']) {
    function setup(mode = 'auto') {
        const classes = new Set();
        const header = {
            classList: {
                add: (...names) => names.forEach(name => classes.add(name)),
                remove: (...names) => names.forEach(name => classes.delete(name)),
                contains: name => classes.has(name),
            },
        };
        const fixedButtons = { classList: header.classList, style: {} };
        const elements = { 'header-mobile': header, 'fixed-buttons': fixedButtons };
        const document = {
            body: {
                scrollTop: 0,
                getAttribute: name => name === 'data-header-mobile' ? mode : 'fixed',
            },
            documentElement: { scrollTop: 0 },
            getElementById: id => elements[id] || null,
            addEventListener: () => {},
            readyState: 'loading',
        };
        let onScroll;
        const window = {
            matchMedia: () => ({ matches: true }),
            addEventListener: (name, handler) => { if (name === 'scroll') onScroll = handler; },
        };
        const context = vm.createContext({ document, window, console });
        vm.runInContext(fs.readFileSync(path.join(__dirname, '..', file), 'utf8') + '\nnew Theme().onScroll();', context);
        return {
            classes,
            scrollTo(position) {
                document.documentElement.scrollTop = position;
                onScroll();
            },
        };
    }

    const page = setup();
    [10, 20, 30].forEach(page.scrollTo);
    assert(page.classes.has('animate__fadeOutUp'), `${file}: slow downward scroll hides the header`);
    [25, 30, 20, 10, 0].forEach(page.scrollTo);
    assert(!page.classes.has('animate__fadeOutUp'), `${file}: slow upward scroll restores the header`);
    assert(page.classes.has('animate__fadeInDown'));

    page.scrollTo(100);
    page.scrollTo(90);
    page.scrollTo(80);
    assert(page.classes.has('animate__fadeOutUp'), `${file}: small reversals respect the threshold`);
    page.scrollTo(70);
    assert(page.classes.has('animate__fadeInDown'), `${file}: accumulated upward movement restores the header`);

    page.scrollTo(0);
    page.scrollTo(21);
    page.scrollTo(1);
    assert(page.classes.has('animate__fadeOutUp'));
    page.scrollTo(0);
    assert(page.classes.has('animate__fadeInDown'), `${file}: reaching the top restores the header`);

    const fixed = setup('fixed');
    fixed.scrollTo(100);
    assert(!fixed.classes.has('animate__fadeOutUp'), `${file}: fixed headers are not animated`);
}
