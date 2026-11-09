/**
 * dsh-paper-agent-skills — bundled skill provider for DeepSeek Harness.
 *
 * Registers the three SKILL.md bundles shipped in `skills/` on `ctx.skills`,
 * so the model-facing skill catalog can list and load them on demand. Each
 * skill keeps its own directory as its resource base, so references and
 * `scripts/` resolve relative to the installed package.
 *
 * @module dsh-paper-agent-skills
 */
import { readFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'

/** Skill provider name; must be unique per host. */
const PROVIDER_NAME = 'paper-agent-skills'

/**
 * Standard precedence rank for packaged skill providers. A packaged skill is
 * outranked by workspace project skills (100/200) and user skills (400/500)
 * that share its name, which is the intended override order.
 */
const BUNDLED_SKILL_RANK = 600

/** Directories under `skills/`, one per skill, in catalog order. */
const SKILL_NAMES = ['academic-paper-writing', 'presentation-slides', 'rebuttal-writing']

/** Absolute skill directory (the skill's resource base). */
const skillDir = (name) => fileURLToPath(new URL(`../skills/${name}/`, import.meta.url))

/** Location of a skill's SKILL.md. */
const skillFile = (name) => new URL(`../skills/${name}/SKILL.md`, import.meta.url)

/**
 * Split YAML frontmatter from a SKILL.md body. Only top-level `key: value`
 * lines are read, which is all the skill catalog needs (name, description);
 * nested metadata is left untouched and the body is returned trimmed.
 * @param raw - complete SKILL.md text.
 * @returns parsed top-level fields and the instruction body.
 */
function parseFrontmatter(raw) {
  const text = raw.replace(/^\uFEFF/, '')
  if (!text.startsWith('---')) return { data: {}, body: text.trim() }
  const end = text.indexOf('\n---', 3)
  if (end === -1) return { data: {}, body: text.trim() }
  const head = text.slice(3, end)
  const body = text.slice(end + 4).trim()
  const data = {}
  for (const line of head.split(/\r?\n/)) {
    if (line.length === 0 || /^[ \t#]/.test(line)) continue
    const match = /^([A-Za-z0-9_-]+):\s*(.*)$/.exec(line)
    if (match === null) continue
    let value = match[2].trim()
    const quoted =
      (value.startsWith("'") && value.endsWith("'")) || (value.startsWith('"') && value.endsWith('"'))
    if (quoted && value.length >= 2) value = value.slice(1, -1)
    data[match[1]] = value
  }
  return { data, body }
}

/**
 * Read one skill's catalog metadata and body.
 * @param name - directory name under `skills/`.
 * @returns the skill name, description, and instruction body.
 */
async function readSkill(name) {
  const { data, body } = parseFrontmatter(await readFile(skillFile(name), 'utf8'))
  return {
    name: data.name ?? name,
    description: data.description ?? '',
    content: body,
  }
}

/**
 * Build one provider catalog candidate. Summaries are cheap and discovery
 * caching is the registry's job, so the definition is rebuilt on load.
 * @param skill - metadata read from SKILL.md.
 * @returns a catalog candidate carrying its resource base and rank.
 */
function candidateFor(skill) {
  return {
    name: skill.name,
    description: skill.description,
    invocation: { modelInvocable: true, userInvocable: true },
    provider: PROVIDER_NAME,
    source: 'bundled',
    resourceBase: { kind: 'directory', path: skillDir(skill.name) },
    rank: BUNDLED_SKILL_RANK,
    locator: skill.name,
  }
}

/** Provider registered on `ctx.skills`. */
const provider = {
  name: PROVIDER_NAME,
  async list() {
    const skills = await Promise.all(SKILL_NAMES.map(readSkill))
    return skills.map(candidateFor)
  },
  async get(candidate) {
    const skill = await readSkill(candidate.locator ?? candidate.name)
    return {
      name: skill.name,
      description: skill.description,
      invocation: { modelInvocable: true, userInvocable: true },
      provider: PROVIDER_NAME,
      source: 'bundled',
      resourceBase: { kind: 'directory', path: skillDir(skill.name) },
      content: skill.content,
    }
  },
}

/** Cordis plugin name. */
export const name = 'paper-agent-skills'

/** Service required by the bundled provider. */
export const inject = ['skills']

/** Register the Paper-Agent skill provider on `ctx.skills`. */
export function apply(ctx) {
  ctx.skills.registerProvider(() => provider)
}
