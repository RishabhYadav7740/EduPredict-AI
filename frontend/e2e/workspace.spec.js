import {expect,test} from '@playwright/test'
import {mkdir} from 'node:fs/promises'
import {resolve} from 'node:path'

const shots=resolve('../reports/screenshots')
test('all nine pages render on desktop without console errors',async ({page})=>{
  const errors=[]
  page.on('pageerror',error=>errors.push(error.message))
  page.on('console',message=>{if(message.type()==='error') errors.push(message.text())})
  const pages=[['/','EduPredict AI'],['/dashboard','Academic analytics'],['/predict','Student score prediction'],
    ['/batch','Batch prediction'],['/history','Student history'],['/analysis','Performance analysis'],
    ['/plan','Personalized improvement plan'],['/what-if','What-if analysis'],['/model','Model performance']]
  for(const [path,title] of pages){
    await page.goto(path)
    await expect(page.getByRole('heading',{level:1,name:title})).toBeVisible()
    await expect(page.getByText('API connected',{exact:true})).toHaveCount(0)
    await expect(page.getByText('Portfolio project',{exact:true})).toHaveCount(0)
    await expect(page.getByRole('alert')).toHaveCount(0)
  }
  expect(errors).toEqual([])
})

test('prediction, history, filter and CSV export',async({page})=>{
  await mkdir(shots,{recursive:true})
  await page.goto('/predict')
  await page.getByRole('button',{name:'Use sample profile'}).click()
  await page.getByRole('button',{name:'Predict score'}).click()
  await expect(page.getByRole('meter')).toBeVisible()
  await page.screenshot({path:resolve(shots,'prediction.png'),fullPage:true,animations:'disabled'})
  await page.getByRole('link',{name:'Student history'}).click()
  await page.getByRole('button',{name:'View',exact:true}).first().click()
  await expect(page.getByRole('meter')).toBeVisible()
  await page.getByRole('button',{name:'Close details'}).click()
  const download=page.waitForEvent('download')
  await page.getByRole('button',{name:'CSV',exact:true}).click()
  expect((await download).suggestedFilename()).toBe('edupredict_results.csv')
  await page.getByRole('textbox',{name:'Search student ID'}).fill('no match here')
  await expect(page.getByText('No predictions match these filters.')).toBeVisible()
  await page.goto('/dashboard')
  await expect(page.getByRole('heading',{name:'Predicted score distribution'})).toBeVisible()
  await page.screenshot({path:resolve(shots,'dashboard.png'),fullPage:true,animations:'disabled'})
})

test('batch, what-if sliders, recommendations, mobile navigation and theme',async({page})=>{
  await page.goto('/batch')
  const download=page.waitForEvent('download')
  await page.getByRole('button',{name:'Sample CSV'}).click()
  expect((await download).suggestedFilename()).toBe('sample_students.csv')
  await page.locator('input[type=file]').setInputFiles(resolve('../data/samples/sample_students.csv'))
  await page.getByRole('button',{name:'Run batch prediction'}).click()
  await expect(page.getByRole('heading',{name:'Batch results'})).toBeVisible()
  await page.goto('/what-if')
  await page.getByRole('button',{name:'Load sample scenario'}).click()
  await page.getByRole('slider',{name:'Attendance slider'}).focus()
  await page.keyboard.press('ArrowLeft')
  await page.getByRole('button',{name:'Compare scenarios'}).click()
  await expect(page.getByRole('heading',{name:/modeled points/})).toBeVisible()
  await page.screenshot({path:resolve(shots,'what-if.png'),fullPage:true,animations:'disabled'})
  await page.goto('/plan')
  await page.getByRole('button',{name:'Use sample profile'}).click()
  await page.getByRole('button',{name:'Generate plan'}).click()
  await expect(page.getByRole('heading',{name:'Weekly routine'})).toBeVisible()
  await page.setViewportSize({width:390,height:844})
  await page.getByRole('button',{name:'Switch to dark mode'}).click()
  await expect(page.locator('html')).toHaveAttribute('data-theme','dark')
  await page.getByRole('button',{name:'Open navigation'}).click()
  await page.getByRole('link',{name:'Dashboard',exact:true}).click()
  await expect(page.getByRole('heading',{name:'Academic analytics'})).toBeVisible()
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390)
  await page.screenshot({path:resolve(shots,'mobile-dark.png'),fullPage:true,animations:'disabled'})
})
