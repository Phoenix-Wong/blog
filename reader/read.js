const key = 'ficoo.agents.'
function read(name) {
  try { return localStorage.getItem(key + name) } catch { return null }
}
function save(name, value) {
  try { localStorage.setItem(key + name, value) } catch {}
}
let size = Number(read('size')) || 18
function resize(delta) {
  size = Math.min(28, Math.max(14, size + delta))
  document.documentElement.style.setProperty('--size', size + 'px')
  save('size', size)
}
resize(0)
document.querySelector('#less').onclick = () => resize(-1)
document.querySelector('#more').onclick = () => resize(1)
const start = document.querySelector('#start')
if (start) {
  const last = read('last')
  const chapter = [...document.querySelectorAll('li a')].find(a => a.pathname === last)
  if (chapter) {
    start.href = last + '?resume'
    start.textContent = '继续阅读 →'
    start.after(document.createElement('br'), chapter.textContent)
  }
} else {
  const path = location.pathname
  const height = () => Math.max(1, document.documentElement.scrollHeight - innerHeight)
  function remember() {
    save('last', path)
    save(path, scrollY / height())
  }
  if (location.search === '?resume' && !location.hash) {
    addEventListener('load', () => scrollTo(0, Number(read(path)) * height()))
  }
  addEventListener('pagehide', remember)
  document.addEventListener('visibilitychange', () => { if (document.hidden) remember() })
}
