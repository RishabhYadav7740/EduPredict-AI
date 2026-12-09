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
    await expect(page.getByText('API connected',{exact:true})).toHaveCount(0)
    await expect(page.getByText('Portfolio project',{exact:true})).toHaveCount(0)
    await expect(page.getByRole('heading',{level:1})).toBeVisible()
  }
  const health=await request.get('/api/health')
  expect((await health.json()).public_demo).toBe(true)
  const analytics=await request.get('/api/analytics')
  const data=await analytics.json()
  expect(data.kpis.predictions).toBe(60)
  expect(data.kpis.students).toBe(60)
  expect(data.records.every(row=>row.demo && Number.isFinite(row.score))).toBe(true)
  await page.goto('/dashboard')
  await expect(page.getByText('Below passing threshold',{exact:true})).toHaveCount(0)
  await expect(page.getByText('Avg. change vs previous',{exact:true})).toHaveCount(0)
  await page.goto('/')
  await expect(page.getByRole('heading',{name:'From profile to score'})).toHaveCount(0)
  await expect(page.getByText(/Educational demonstration\. Use actual assessments/)).toHaveCount(0)
  await page.goto('/model')
  await expect(page.getByRole('heading',{name:'Actual vs predicted scores'})).toBeVisible()
  await expect(page.getByRole('heading',{name:'Prediction interval evaluation'})).toHaveCount(0)
  await expect(page.getByRole('heading',{name:'Known limitations'})).toHaveCount(0)
  await page.goto('/predict')
  await page.getByRole('button',{name:'Use sample profile'}).click()
  await page.getByRole('button',{name:'Predict score'}).click()
  await expect(page.getByRole('meter')).toBeVisible()
  expect(Number(await page.getByRole('meter').getAttribute('aria-valuenow'))).toBeGreaterThan(0)
  expect(errors).toEqual([])
})
