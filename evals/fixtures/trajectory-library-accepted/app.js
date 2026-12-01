/* Local desk prototype: inventory is immutable; returns are keyed by unique item ID.
   Browser-only storage is intentionally not a shared library record. */
const storageKey = 'good-neighbors-returns-v1';
let returned = {};
try {
  const saved = JSON.parse(localStorage.getItem(storageKey) || '{}');
  for (const item of inventory) if (typeof saved?.[item.id] === 'string' && !Number.isNaN(Date.parse(saved[item.id]))) returned[item.id] = saved[item.id];
} catch { document.querySelector('#storage-warning').hidden = false; }
let filter = 'out';
let selected = null;
let noticeTimer;
const $ = selector => document.querySelector(selector);
const escapeHtml = text => String(text).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const drawings = {
  drill: '<path d="M9 15h29v17H9zM38 20h10v7H38M48 23h9M19 32h12l-3 17H15zM12 49h21v7H12z"/><path d="M15 20h14M15 25h9M32 15v17"/>',
  sander: '<path d="M9 40h44v11H9zM15 40V25l9-9h17l7 12v12M24 16v-5h16v10H24M12 51v4h39v-4"/><path d="M20 29h22M20 34h15"/>',
  meter: '<rect x="19" y="14" width="27" height="43" rx="4"/><path d="M25 14V6M40 14V6"/><rect x="24" y="21" width="17" height="15" rx="1"/><circle cx="32" cy="45" r="3"/>',
  saw: '<path d="m9 51 5 5 25-28-5-5Z"/><path d="m34 23 7-9 17-5-2 6-5 1-1 4-5 1-1 4-5 3Z"/><path d="m11 47 8 7"/>'
};
function art(item) { const key = item.id[0] === 'd' ? 'drill' : item.id[0] === 's' ? 'sander' : item.id[0] === 'm' ? 'meter' : 'saw'; return `<div class="tool-art" aria-hidden="true"><svg viewBox="0 0 64 64">${drawings[key]}</svg></div>`; }
function save() { try { localStorage.setItem(storageKey, JSON.stringify(returned)); } catch { $('#storage-warning').hidden = false; } }
function announce(message) { clearTimeout(noticeTimer); $('#notice').textContent = message; $('#notice').hidden = false; noticeTimer = setTimeout(() => $('#notice').hidden = true, 5500); }
function render() {
  const query = $('#search').value.trim().toLowerCase();
  $('#clear').hidden = !query;
  const count = inventory.filter(item => returned[item.id]).length;
  $('#out-count').textContent = inventory.length - count;
  $('#returned-count').textContent = count;
  for (const [id, value] of [['out-tab','out'],['returned-tab','returned']]) { $( '#'+id).classList.toggle('active', filter === value); $('#'+id).setAttribute('aria-pressed', filter === value); }
  const matches = inventory.filter(item => Boolean(returned[item.id]) === (filter === 'returned') && `${item.name} ${item.member} ${item.id}`.toLowerCase().includes(query));
  $('#result-info').textContent = `${matches.length} ${filter === 'out' ? 'on-loan' : 'returned'} loans shown`;
  $('#loans').innerHTML = matches.map(item => {
    const done = returned[item.id];
    const time = done ? new Date(done).toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'}) : '';
    return `<article class="loan ${done ? 'returned' : ''}" aria-label="${escapeHtml(item.name)}, ${item.id.toUpperCase()}, ${escapeHtml(item.member)}"><div class="card-content">${art(item)}<div class="tool-info"><span class="item-id">ITEM ${item.id.toUpperCase()}</span><h3>${escapeHtml(item.name)}</h3><p class="borrower"><strong>${escapeHtml(item.member)}</strong> <span aria-hidden="true">·</span> ${done ? 'Loan closed' : `Due ${item.due}`}</p>${done ? `<span class="returned-tag">✓ Returned at ${time}</span>` : ''}</div></div><div class="card-bottom"><span class="condition ${item.condition === 'Ready' ? '' : 'inspect'}">${item.condition === 'Ready' ? (done ? 'Ready to lend' : 'Ready') : 'Needs inspection'}</span>${done ? `<button class="undo" data-undo="${item.id}" aria-label="Undo return of ${item.id.toUpperCase()} for ${item.member}">Undo return</button>` : `<button class="return-button" data-return="${item.id}" aria-label="Check in ${item.id.toUpperCase()} for ${item.member}">Check in <span aria-hidden="true">↙</span></button>`}</div></article>`;
  }).join('') || `<div class="empty"><h3>${query ? 'No matching loans' : filter === 'returned' ? 'Good things come back.' : 'All tools accounted for.'}</h3><p>${query ? 'Try a borrower’s name, tool name, or item ID.' : filter === 'returned' ? 'Checked-in tools will appear here, with a return time.' : 'Every sample loan has been returned. Nice work.'}</p>${query ? '<button class="return-button" data-clear>Clear search</button>' : ''}</div>`;
}
$('#search').addEventListener('input', render);
function clearSearch() { $('#search').value = ''; render(); $('#search').focus(); }
$('#clear').addEventListener('click', clearSearch);
$('#out-tab').addEventListener('click', () => { filter = 'out'; render(); });
$('#returned-tab').addEventListener('click', () => { filter = 'returned'; render(); });
$('#loans').addEventListener('click', event => {
  const button = event.target.closest('button');
  if (!button) return;
  if (button.hasAttribute('data-clear')) return clearSearch();
  if (button.dataset.undo) {
    const item = inventory.find(item => item.id === button.dataset.undo);
    delete returned[item.id]; save(); render(); $('#returned-tab').focus();
    announce(`${item.id.toUpperCase()} · ${item.member} — return undone. Back on loan.`); return;
  }
  selected = inventory.find(item => item.id === button.dataset.return);
  if (!selected || returned[selected.id]) return;
  $('#confirm-details').innerHTML = `<span class="item-id">ITEM ${selected.id.toUpperCase()}</span><h3>${escapeHtml(selected.name)}</h3><p class="borrower">Borrowed by <strong>${escapeHtml(selected.member)}</strong> · Due ${selected.due}</p>`;
  $('#condition-note').textContent = selected.condition === 'Ready' ? 'Have the tool in hand? Confirm to close this loan and mark it ready to lend.' : 'This tool needs inspection. Check it in, then set it aside for review. It will not be marked ready to lend.';
  $('#confirm').returnValue = '';
  $('#confirm').showModal();
  $('#confirm-return').focus();
});
$('#confirm').addEventListener('close', () => {
  if ($('#confirm').returnValue !== 'confirm' || !selected || returned[selected.id]) return;
  returned[selected.id] = new Date().toISOString(); save(); render();
  announce(`✓ ${selected.id.toUpperCase()} · ${selected.member} — returned${selected.condition !== 'Ready' ? '. Set aside for inspection.' : '.'}`);
  $('#returned-tab').focus(); selected = null;
});
render();
