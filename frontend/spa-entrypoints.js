import { copyFile, mkdir } from 'node:fs/promises'

const routes = ['dashboard','predict','batch','history','analysis','plan','what-if','model']
await Promise.all(routes.map(async route => {
  await mkdir('dist/' + route,{recursive:true})
  await copyFile('dist/index.html','dist/' + route + '/index.html')
  await copyFile('dist/index.html','dist/' + route + '.html')
}))
