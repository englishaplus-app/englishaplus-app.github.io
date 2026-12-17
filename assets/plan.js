/* "Lập lịch ôn thi học kì 1" study planner. Plain JavaScript, no libraries.
   Runs fully in the browser; nothing is sent anywhere. */
(function () {
  var form = document.getElementById('pl');
  if (!form) return;
  var out = document.getElementById('pl-result');
  var dateEl = document.getElementById('pl-date');
  var unitEl = document.getElementById('pl-unit');
  var minEl = document.getElementById('pl-min');
  var restEl = document.getElementById('pl-sun');
  var DOW = ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
  var MAX = { 1: 16, 2: 16, 3: 20, 4: 20, 5: 20 };
  var DEF = { 1: 8, 2: 8, 3: 10, 4: 10, 5: 10 };

  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function vn(d) { return DOW[d.getDay()] + ' ' + d.getDate() + '/' + (d.getMonth() + 1); }
  function today() { var t = new Date(); return new Date(t.getFullYear(), t.getMonth(), t.getDate()); }
  function grade() { var r = form.querySelector('input[name="g"]:checked'); return r ? +r.value : 3; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function fillUnits(keep) {
    var g = grade(), max = MAX[g], cur = keep ? +unitEl.value : DEF[g];
    if (!cur || cur > max) cur = DEF[g];
    var h = '';
    for (var i = 1; i <= max; i++) h += '<option value="' + i + '"' + (i === cur ? ' selected' : '') + '>Unit 1 tới Unit ' + i + '</option>';
    unitEl.innerHTML = h;
  }

  // Split units 1..n into k groups as evenly as possible, in order.
  function groups(n, k) {
    var res = [], start = 1;
    for (var i = 0; i < k; i++) {
      var size = Math.floor(n / k) + (i < n % k ? 1 : 0);
      if (size > 0) { res.push([start, start + size - 1]); start += size; }
    }
    return res;
  }
  function label(r) { return r[0] === r[1] ? 'Unit ' + r[0] : 'Unit ' + r[0] + '–' + r[1]; }

  function render() {
    var g = grade(), n = +unitEl.value, mins = +minEl.value, rest = restEl.value;
    var t0 = today(), exam = dateEl.value ? new Date(dateEl.value + 'T00:00:00') : null;
    if (!exam || isNaN(exam)) { out.innerHTML = '<p>Chọn ngày thi để xem lịch.</p>'; return; }
    var days = [];
    for (var d = new Date(t0); d < exam; d.setDate(d.getDate() + 1)) {
      if (rest !== 'none' && d.getDay() === +rest) days.push({ date: new Date(d), rest: true });
      else days.push({ date: new Date(d), rest: false });
    }
    var study = days.filter(function (x) { return !x.rest; });
    if (study.length < 2) {
      out.innerHTML = '<p class="pl-warn">Còn quá ít ngày để chia lịch.</p><p>Hôm nay cho con làm một đề thử có tính giờ, xem lại các câu sai, rồi đi ngủ sớm. Thuộc từ vựng chắc vẫn là phần lấy điểm nhanh nhất.</p>';
      return;
    }
    // Last study day: light review. The one before it: timed practice test.
    var plan = [];
    var unitDays = study.length - 2;
    var reviews = [];
    var tasks = [];
    var free = 0;
    if (unitDays >= 1) {
      var spare = unitDays - n;
      // Grades 3-5 have a Review after every 5 Units; give it a day when there is room.
      if (g >= 3) for (var r = 5; r <= n; r += 5) reviews.push(r);
      var useReviews = spare >= reviews.length && reviews.length > 0;
      var slots = useReviews ? unitDays - reviews.length : unitDays;
      var gs = groups(n, Math.min(n, slots));
      var extra = slots - gs.length; // spare days after every unit has its own day
      gs.forEach(function (rg) {
        tasks.push({ kind: 'unit', text: label(rg), units: rg });
        if (useReviews && reviews.indexOf(rg[1]) !== -1) tasks.push({ kind: 'review', text: 'Ôn tổng hợp Unit ' + (rg[1] - 4) + '–' + rg[1] });
      });
      // Extra days: a second pass over the Units, two at a time at most.
      var againN = Math.min(extra, Math.ceil(n / 2));
      var thirds = againN > 0 ? groups(n, againN) : [];
      thirds.forEach(function (rg) { tasks.push({ kind: 'again', text: 'Ôn lại ' + label(rg) + ': chỉ những từ và câu con còn sai' }); });
      free = extra - againN;
    }
    tasks.push({ kind: 'test', text: 'Làm một đề thi thử có tính giờ, chấm và đánh dấu câu sai' });
    tasks.push({ kind: 'light', text: 'Ôn nhẹ các câu sai hôm qua, đọc to từ vựng, đi ngủ sớm' });

    var i = 0, rows = '', seen = 0, freeStart = null, freeEnd = null;
    days.forEach(function (x) {
      if (!x.rest && seen < free) { seen++; if (!freeStart) freeStart = x.date; freeEnd = x.date; x.skip = true; }
    });
    if (freeStart) rows += '<tr class="rest"><td>' + vn(freeStart) + (freeEnd > freeStart ? ' – ' + vn(freeEnd) : '') + '</td><td>Chưa cần ôn thi. Con học bài trên lớp như bình thường, mỗi ngày nghe lại từ vựng vài phút.</td></tr>';
    days.forEach(function (x) {
      if (x.skip) return;
      if (freeStart && x.date < freeEnd) return;
      if (x.rest) { rows += '<tr class="rest"><td>' + vn(x.date) + '</td><td>Nghỉ, cho con chơi</td></tr>'; return; }
      var tk = tasks[i++];
      var txt = esc(tk.text);
      if (tk.kind === 'unit') {
        var many = tk.units[1] - tk.units[0] + 1;
        txt = '<strong>' + esc(tk.text) + '</strong>: từ vựng và mẫu câu, rồi bài nghe, đọc, viết của ' + (many > 1 ? 'các Unit này' : 'Unit');
      } else if (tk.kind === 'review') {
        txt = '<strong>' + esc(tk.text) + '</strong> (phần Review trong sách)';
      }
      rows += '<tr' + (tk.kind === 'test' ? ' class="exam"' : '') + '><td>' + vn(x.date) + '</td><td>' + txt + '</td></tr>';
    });
    rows += '<tr class="exam"><td>' + vn(exam) + '</td><td>Ngày thi. Ăn sáng no, mang đủ bút chì, tẩy.</td></tr>';

    var crowd = n > Math.max(unitDays, 1);
    var split = mins <= 15 ? [6, 5, 4] : mins <= 20 ? [8, 7, 5] : mins <= 30 ? [10, 10, 10] : [15, 15, 15];
    var head = '<span class="pick">Lịch của con · Lớp ' + g + ' · Unit 1 tới ' + n + '</span>' +
      '<h3>' + (study.length - free) + ' buổi ôn, ' + mins + ' phút mỗi buổi</h3>' +
      '<p class="mt0">Mỗi buổi chia 3 phần: <strong>' + split[0] + ' phút</strong> từ vựng và mẫu câu, <strong>' + split[1] + ' phút</strong> nghe và đọc to, <strong>' + split[2] + ' phút</strong> bài tập đọc, viết.</p>' +
      (crowd ? '<p class="pl-warn">Còn ít ngày nên mỗi buổi phải ôn nhiều Unit. Ưu tiên từ vựng và mẫu câu trước, phần đó chiếm nhiều điểm và học nhanh nhất.</p>' : '');
    out.innerHTML = head +
      '<div class="table-wrap"><table class="pl-table"><thead><tr><th>Ngày</th><th>Ôn gì</th></tr></thead><tbody>' + rows + '</tbody></table></div>' +
      '<div class="cta-row no-print"><button type="button" class="btn btn-ghost btn-sm" id="pl-print">In lịch này</button>' +
      '<a class="btn btn-primary btn-sm" href="' + esc(form.closest('.tool').getAttribute('data-store') || '/') + '">Ôn từng Unit trong English A+</a></div>' +
      '<p class="also">Trong app English A+, con chọn Lớp ' + g + ', vào đúng Unit trong lịch, mỗi Unit có 8 phần từ từ vựng tới bài tự kiểm tra. Buổi thi thử, con làm đề cuối kì trong app, chấm thang 10 theo 4 kỹ năng.</p>';
    var pb = document.getElementById('pl-print');
    if (pb) pb.addEventListener('click', function () { window.print(); });
  }

  var d0 = today(); d0.setDate(d0.getDate() + 14);
  dateEl.value = iso(d0);
  dateEl.min = iso(today());
  fillUnits(false);
  form.addEventListener('change', function (e) {
    if (e.target.name === 'g') fillUnits(false);
    render();
  });
  dateEl.addEventListener('input', render);
  render();
})();
