// ```python run  -> the code block gets "Run", "Edit" and "Reset" buttons
// (theme/PyRunCode.vue). The course-kit only knows ```js run, so this adds the
// Python variant to the markdown config that defineCourse() returns. Call it
// before withLocales(): the translated pages are rendered with the same options.
//
// The saved output: when outputs/NN-topic.json exists (written by
// trainer/tools/run-examples.mjs NN --save), each block gets its output from it, by a
// hash of its code, and the page shows it without a Run. ```python run hidden: no
// saved output (the output answers a question). ```python run varies: its output
// changes on every run (a timing); npm run check does not compare it. A block whose code changed after the
// --save has no entry: it shows no output until Run (npm run check reports it).
import fs from 'node:fs'
import path from 'node:path'
import { createHash } from 'node:crypto'
import { fileURLToPath } from 'node:url'

const outputsDir = path.join(path.dirname(fileURLToPath(import.meta.url)), 'outputs')
const outputsCache = new Map()   // file -> { mtime, outputs }

/** The saved outputs of a page (en or bg: the same code blocks), or null. */
function savedOutputs(relativePath) {
  const file = path.join(outputsDir, path.basename(relativePath || '', '.md') + '.json')
  let mtime
  try { mtime = fs.statSync(file).mtimeMs } catch { return null }
  const cached = outputsCache.get(file)
  if (cached?.mtime === mtime) return cached.outputs
  const outputs = JSON.parse(fs.readFileSync(file, 'utf8'))
  outputsCache.set(file, { mtime, outputs })
  return outputs
}

// the same hash as blockId() in trainer/tools/run-examples.mjs
const blockId = code => createHash('sha1').update(code.replace(/\n$/, '')).digest('hex').slice(0, 8)

export function pythonRun(config) {
  const markdown = (config.markdown ??= {})
  const kitConfig = markdown.config
  markdown.config = md => {
    kitConfig?.(md)
    const fence = md.renderer.rules.fence
    md.renderer.rules.fence = (tokens, idx, options, env, self) => {
      const token = tokens[idx]
      const info = token.info.trim().split(/\s+/)
      const lang = info[0].split('{')[0]   // python{2,4} run: lines 2 and 4 highlighted
      if ((lang === 'python' || lang === 'py') && info.includes('run')) {
        token.info = info.filter(word => !['run', 'hidden', 'varies'].includes(word)).join(' ')
        const code = Buffer.from(token.content, 'utf8').toString('base64')
        const saved = info.includes('hidden') ? null : savedOutputs(env.relativePath)?.[blockId(token.content)]
        const output = saved ? ` output="${Buffer.from(JSON.stringify(saved), 'utf8').toString('base64')}"` : ''
        return `<PyRunCode code="${code}"${output}>${fence(tokens, idx, options, env, self)}</PyRunCode>`
      }
      return fence(tokens, idx, options, env, self)
    }
  }
  return config
}
