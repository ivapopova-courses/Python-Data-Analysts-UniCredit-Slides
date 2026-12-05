// "In this page": a click on a section (## 2. NumPy arrays) shows or hides its
// subsections (### 2.1. ...). They start hidden; the section the reader is in opens
// by itself and closes again when the reader moves on to another section. A click
// changes only the moment: a section opened by a click stays open until the reader
// has been in it and left it, the section the reader closed stays closed while the
// reader is in it. VitePress renders the outline
// itself (VPDocOutlineItem.vue), so this only adds data-fold="open|closed" to each
// <li> with a sublist (outlineFold.css hides the closed ones). When the current
// subsection is hidden, its section is marked (outline-parent-active) and the
// outline marker is moved to it.

const ROOT_ITEMS = '.VPDocAsideOutline ul.root > li'
let current = null // the <li> of the section the reader is in

function sync() {
  const outline = document.querySelector('.VPDocAsideOutline')
  if (!outline) return
  const items = [...outline.querySelectorAll(ROOT_ITEMS)].filter(li => li.querySelector(':scope > ul'))
  for (const li of items) if (!li.dataset.fold) li.dataset.fold = 'closed'

  const active = outline.querySelector('.outline-link.active')
  const section = active?.closest(ROOT_ITEMS)
  if (section !== current) {
    if (current) current.dataset.fold = 'closed'
    if (section) section.dataset.fold = 'open'
    current = section
  }

  const hidden = section?.dataset.fold === 'closed' && active !== section.firstElementChild
  for (const a of outline.querySelectorAll('.outline-parent-active')) {
    if (!hidden || a !== section.firstElementChild) a.classList.remove('outline-parent-active')
  }
  const target = hidden ? section.firstElementChild : active
  if (hidden && !target.classList.contains('outline-parent-active')) target.classList.add('outline-parent-active')
  const marker = outline.querySelector('.outline-marker')
  if (marker && target) {
    const top = target.offsetTop + 39 + 'px' // as VitePress (composables/outline.js)
    if (marker.style.top !== top) marker.style.top = top
  }
}

let queued = false
function schedule() {
  if (queued) return
  queued = true
  requestAnimationFrame(() => { queued = false; sync() })
}

export function setupOutlineFold() {
  document.addEventListener('click', e => {
    const a = e.target.closest?.(`${ROOT_ITEMS} > a.outline-link`)
    const li = a?.parentElement
    if (!li?.dataset.fold) return
    li.dataset.fold = li.dataset.fold === 'open' ? 'closed' : 'open'
    schedule()
  })
  // the outline is rendered again on every page, and VitePress moves the
  // "active" class while the page scrolls
  new MutationObserver(schedule).observe(document.body, {
    childList: true, subtree: true, attributes: true, attributeFilter: ['class']
  })
  sync()
}
