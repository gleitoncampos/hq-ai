#!/usr/bin/env node
// Guarda de despacho (PreToolUse em Agent|Task).
// - stan-lee nunca é acionado por Agent(): mudar agente e skill só em sessão aberta pela pessoa.
// - jack-kirby só é acionado por stan-lee; sem agent_type (sessão da pessoa), passa.
// - agente stanlee só aciona quem está no `despacha` dele (topologia.json, gravado pelo adaptador).
import { readFile } from 'node:fs/promises'

async function lerStdin() {
  const p = []
  for await (const c of process.stdin) p.push(c)
  return Buffer.concat(p).toString('utf8')
}

function nomeCurto(v) {
  if (typeof v !== 'string') return ''
  return (v.includes(':') ? v.split(':').pop() : v).trim().toLowerCase()
}

const EXCLUSIVOS = {
  'stan-lee': {
    quemPode: null,
    razao: 'Mudança de definição só acontece em sessão aberta pela pessoa responsável. Reporte o achado por texto.',
  },
  'jack-kirby': {
    quemPode: 'stan-lee',
    razao: 'Só stan-lee aciona o gate de PR das definições. Para código de produto, use living-tribunal.',
  },
}

// Alvos permitidos a quem chama; null = sem restrição (fora do mapa, ou mapa ilegível).
async function permitidos(agentType) {
  const quem = nomeCurto(agentType)
  if (!quem) return null
  const prefixo = agentType.trim().toLowerCase()
  if (prefixo.includes(':') && !prefixo.startsWith('stanlee-')) return null
  try {
    const mapa = JSON.parse(await readFile(new URL('./topologia.json', import.meta.url), 'utf8'))
    return Object.hasOwn(mapa, quem) && Array.isArray(mapa[quem]) ? mapa[quem] : null
  } catch {
    return null
  }
}

function negar(razao) {
  process.stdout.write(JSON.stringify({
    hookSpecificOutput: {
      hookEventName: 'PreToolUse',
      permissionDecision: 'deny',
      permissionDecisionReason: `Guarda stanlee: ${razao}`,
    },
  }))
}

async function main() {
  let dados
  try { dados = JSON.parse(await lerStdin()) } catch { return }
  // Sem subagent_type o runtime aciona general-purpose: a topologia vale para ele.
  const informado = dados?.tool_input?.subagent_type
  const alvo = typeof informado === 'string' && informado ? informado : 'general-purpose'
  const regra = EXCLUSIVOS[nomeCurto(alvo)]
  const quem = nomeCurto(dados?.agent_type)
  if (regra && !(regra.quemPode && (quem === '' || quem === regra.quemPode))) {
    negar(`${alvo.trim()} não se aciona por Agent(). ${regra.razao}`)
    return
  }
  const lista = await permitidos(dados?.agent_type)
  if (!lista) return
  // Alvo de outro plugin não vale pelo nome curto; o prefixo vai na mensagem.
  const completo = alvo.trim().toLowerCase()
  const alheio = completo.includes(':') && !completo.startsWith('stanlee-')
  if (alheio || !lista.some((n) => nomeCurto(n) === nomeCurto(alvo))) {
    negar(`${quem} não despacha ${alheio ? alvo.trim() : alvo.split(':').pop().trim()}. Alvos permitidos: ${lista.join(', ')}.`)
  }
}

main()
