document.querySelectorAll('.sim-bubble').forEach(function (box) {
  var START = [5, 3, 8, 1, 4], a, j, end, swapped, done;
  var cells = box.querySelectorAll('.cell'), vals = box.querySelectorAll('.val');
  var msg = box.querySelector('output'), next = box.querySelector('.next');
  function draw(pair, text) {
    a.forEach(function (v, i) {
      vals[i].textContent = v;
      var cls = 'cell box';
      if (done || i > end) cls += ' ok';
      else if (pair && (i === pair[0] || i === pair[1])) cls += ' hi';
      cells[i].setAttribute('class', cls);
    });
    msg.textContent = text;
    next.disabled = done;
  }
  function reset() {
    a = START.slice(); j = 0; end = a.length - 1; swapped = false; done = false;
    draw(null, 'Bấm "Bước tiếp" để so sánh cặp đầu tiên.');
  }
  next.addEventListener('click', function () {
    var x = a[j], y = a[j + 1], pair = [j, j + 1], text;
    if (x > y) { a[j] = y; a[j + 1] = x; swapped = true; text = x + ' > ' + y + ': đổi chỗ.'; }
    else text = x + ' <= ' + y + ': giữ nguyên.';
    j++;
    if (j >= end) {
      if (!swapped || end === 1) { done = true; text += ' Xong! Mảng đã sắp xếp.'; }
      else { text += ' Hết một lượt, số lớn nhất còn lại đã về cuối.'; end--; j = 0; swapped = false; }
    }
    draw(pair, text);
  });
  box.querySelector('.reset').addEventListener('click', reset);
  reset();
});
document.querySelectorAll('.sim-pixel').forEach(function (box) {
  var ix = box.querySelector('[name=x]'), iy = box.querySelector('[name=y]'), out = box.querySelector('output');
  function calc() {
    var x = Number(ix.value), y = Number(iy.value);
    if (ix.value === '' || iy.value === '' || !Number.isInteger(x) || !Number.isInteger(y) || x < 0 || x > 63 || y < 0 || y > 31) {
      out.textContent = 'x phải từ 0 đến 63, y phải từ 0 đến 31.';
      return;
    }
    var n = y * 64 + x;
    out.textContent = 'Ô số ' + y + ' × 64 + ' + x + ' = ' + n + '. Địa chỉ = 0x10010000 + ' + n + ' × 4 = 0x' +
      (0x10010000 + n * 4).toString(16).toUpperCase();
  }
  ix.addEventListener('input', calc);
  iy.addEventListener('input', calc);
  calc();
});
document.querySelectorAll('.copy').forEach(function (box) {
  var area = box.querySelector('textarea'), note = box.querySelector('.copied');
  box.querySelector('.copybtn').addEventListener('click', function () {
    function done() { note.textContent = 'Đã sao chép.'; }
    function old() {
      area.focus(); area.select();
      if (document.execCommand('copy')) done(); else note.textContent = 'Đã bôi đen, bấm Ctrl+C.';
    }
    if (navigator.clipboard) navigator.clipboard.writeText(area.value).then(done, old); else old();
  });
});
(function () {
  var section = document.getElementById('vandap'), all = document.getElementById('qa-all');
  if (!all) return;
  var list = Array.prototype.slice.call(section.querySelectorAll('details.qa')), last = null;
  function label() {
    all.textContent = list.every(function (d) { return d.open; }) ? 'Đóng tất cả đáp án' : 'Mở tất cả đáp án';
  }
  function show(d) {
    d.scrollIntoView({ block: 'center' });
    d.querySelector('summary').focus({ preventScroll: true });
  }
  all.addEventListener('click', function () {
    var open = !list.every(function (d) { return d.open; });
    list.forEach(function (d) { d.open = open; });
    label();
  });
  document.getElementById('qa-rand').addEventListener('click', function () {
    var rest = list.filter(function (d) { return d !== last; });
    last = rest[Math.floor(Math.random() * rest.length)];
    last.open = false;
    show(last);
  });
  section.querySelectorAll('a[href^="#vd"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var d = document.getElementById(a.getAttribute('href').slice(1));
      e.preventDefault();
      d.open = true;
      show(d);
    });
  });
  list.forEach(function (d) { d.addEventListener('toggle', label); });
})();
