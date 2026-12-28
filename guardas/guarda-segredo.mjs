#!/usr/bin/env node
// Guarda de segredo (PreToolUse em Read|Edit|Write|Grep|Bash).
// Decide só pelo nome do arquivo, nunca pelo conteúdo. Nega *.env, .env.*, *.pem, *.key, id_rsa*/id_ed25519*.
// Permite .env.example. No Bash, nega quando um comando de leitura cita um desses arquivos.
async function lerStdin() {
  const p = []
  for await (const c of process.stdin) p.push(c)
  return Buffer.concat(p).toString('utf8')
}

const PERMITIDO = /^\.env\.example$/i
const SEGREDO = [/(^|\.)env$/i, /^\.env(\.|rc$|\*|$)/i, /\.(pem|key)$/i, /^id_(rsa|ed25519|ecdsa|dsa)/i]
const LEITOR = /(^|[\s;&|(])(cat|less|more|head|tail|grep|egrep|rg|awk|sed|source|\.|bat|strings|xxd|od|base64|nl|tac)(?=[\s<])/i

function ehSegredo(caminho) {
  if (typeof caminho !== 'string' || !caminho.trim()) return false
  const base = caminho.trim().replace(/^["']|["']$/g, '').split(/[\\/]/).pop()
  if (PERMITIDO.test(base)) return false
  return SEGREDO.some((rx) => rx.test(base))
}

function motivo(dados) {
  const t = dados?.tool_name
  const e = dados?.tool_input ?? {}
  if (['Read', 'Edit', 'Write'].includes(t)) return ehSegredo(e.file_path) ? e.file_path : null
  if (t === 'Grep') return [e.path, e.glob].find(ehSegredo) ?? null
  if (t === 'Bash' && typeof e.command === 'string') {
    for (const trecho of e.command.split(/&&|\|\||[;|\n]/)) {
      if (!LEITOR.test(' ' + trecho)) continue
      const alvo = trecho.split(/[\s<>]+/).find(ehSegredo)
      if (alvo) return alvo
    }
  }
  return null
}

async function main() {
  let dados
  try { dados = JSON.parse(await lerStdin()) } catch { return }
  const m = motivo(dados)
  if (!m) return
  process.stdout.write(JSON.stringify({
    hookSpecificOutput: {
      hookEventName: 'PreToolUse',
      permissionDecision: 'deny',
      permissionDecisionReason: `Guarda stanlee: ${m} parece arquivo de segredo. Cite o nome da chave, nunca o valor.`,
    },
  }))
}

main()
