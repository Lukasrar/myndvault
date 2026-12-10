import { spawnSync } from 'node:child_process'

function run(command, args, env = process.env) {
  const result = spawnSync(command, args, {
    env,
    shell: process.platform === 'win32',
    stdio: 'inherit',
  })

  if (result.error) {
    throw result.error
  }

  if (result.status !== 0) {
    process.exit(result.status ?? 1)
  }
}

const backendEnv = { ...process.env }
delete backendEnv.VIRTUAL_ENV

console.log('Syncing backend dependencies...')
run('uv', ['sync', '--project', 'apps/backend'], backendEnv)

console.log('Installing frontend dependencies...')
run('npm', ['ci', '--prefix', 'apps/frontend'])

console.log('Dependencies synced.')
