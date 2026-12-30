'use strict';
const boxes = Array.from(document.querySelectorAll('input[type=checkbox]'));
function showCount() {
  const count = boxes.filter(b => b.checked).length;
  document.querySelector('output').textContent = '本页已核对 ' + count + ' / ' + boxes.length;
  document.querySelector('progress').value = count;
}
if (boxes.length && document.querySelector('output')) {
  boxes.forEach(box => box.addEventListener('change', showCount));
  showCount();
}
document.querySelectorAll('button').forEach(b => b.addEventListener('click', () => window.print()));
for (const label of document.querySelectorAll('[data-check]')) {
  const age = Date.now() - Date.parse(label.dataset.check);
  if (age > 7 * 86400000 || age < 0) label.textContent += ' · 快照可能过期，请复查原公告';
}
