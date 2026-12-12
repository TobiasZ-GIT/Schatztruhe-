/* Shared by the sales papers: fields typed once are kept in this browser, and the print button */
{
  const KEY = 'vertrieb:';
  const read = k => { try { return localStorage.getItem(KEY + k); } catch (e) { return null; } };
  const write = (k, v) => { try { localStorage.setItem(KEY + k, v); } catch (e) {} };

  // contenteditable fields: plain text only, saved under their data-store key, the same key on every paper
  for (const el of document.querySelectorAll('[data-store]')) {
    const v = read(el.dataset.store);
    if (v !== null) el.textContent = v;
    el.addEventListener('input', () => {
      if (el.children.length) el.textContent = el.textContent; // drop pasted markup, plain text with & or < stays untouched
      write(el.dataset.store, el.textContent.trim());
      for (const o of document.querySelectorAll(`[data-store="${el.dataset.store}"]`)) if (o !== el) o.textContent = el.textContent;
    });
    el.addEventListener('keydown', e => { if (e.key === 'Enter' && !el.dataset.multi) { e.preventDefault(); el.blur(); } });
  }

  // form controls keep their values too
  for (const el of document.querySelectorAll('[data-keep]')) {
    let v = read(el.dataset.keep);
    if (el.tagName === 'SELECT' && ![...el.options].some(o => o.value === v)) v = null; // an option that no longer exists (old 19 %) keeps the default
    if (v !== null) { if (el.type === 'checkbox' || el.type === 'radio') el.checked = v === '1'; else el.value = v; }
    el.addEventListener('input', () => write(el.dataset.keep, el.type === 'checkbox' || el.type === 'radio' ? (el.checked ? '1' : '0') : el.value));
    el.addEventListener('change', () => write(el.dataset.keep, el.type === 'checkbox' || el.type === 'radio' ? (el.checked ? '1' : '0') : el.value));
  }

  const btn = document.getElementById('drucken'), tip = document.getElementById('druckTipp');
  if (btn) btn.addEventListener('click', () => {
    try { window.print(); } catch (e) {}
    if (tip) tip.hidden = false; // in some viewers printing is blocked: the tip says where it works
  });
}
