import {expect,test} from '@playwright/test'

test.skip(process.env.EDUPREDICT_PRODUCTION !== '1','Run after a hosted deployment.')

test('hosted deep links, seeded dashboard and real score prediction', async ({page,request})=>{
  test.setTimeout(90000)
  const errors=[]
  page.on('pageerror', error=>errors.push(error.message))
  page.on('console', message=>{if(message.type()==='error') errors.push(message.text())})
  const paths=['/','/dashboard','/predict','/batch','/history','/analysis','/plan','/what-if','/model']
  for(const path of paths) {
    const response=await page.goto(path)
    expect(response.status(), path).toBe(200)
    await expect(page.getByText('API connected')).toBeVisible()
    await expect(page.getByRole('heading',{level:1})).toBeVisible()
  }
  const health=await request.get('/api/health')
  expect((await health.json()).public_demo).toBe(true)
  const analytics=await request.get('/api/analytics')
  expect((await analytics.json()).kpis.predictions).toBe(15)
  await page.goto('/predict')
  await page.getByRole('button',{name:'Use sample profile'}).click()
  await page.getByRole('button',{name:'Predict score'}).click()
  await expect(page.getByRole('meter')).toBeVisible()
  expect(Number(await page.getByRole('meter').getAttribute('aria-valuenow'))).toBeGreaterThan(0)
  expect(errors).toEqual([])
})


