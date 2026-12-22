// Development-only generator. No country lookup leaves the server at runtime.
import {mkdir,writeFile} from 'node:fs/promises'
const commit=await (await fetch('https://api.github.com/repos/pycountry/pycountry/commits?path=src/pycountry/databases/iso3166-1.json&per_page=1')).json()
if(!commit[0]?.sha) throw new Error('Country source revision unavailable')
const url=`https://raw.githubusercontent.com/pycountry/pycountry/${commit[0].sha}/src/pycountry/databases/iso3166-1.json`
const response=await fetch(url)
if(!response.ok) throw new Error('Country data unavailable')
const source=(await response.json())['3166-1']
if(source.length!==249) throw new Error('Review ISO dataset change before regenerating')
const locales=['fa','en','ar','tr']
const names=Object.fromEntries(locales.map(locale=>[locale,new Intl.DisplayNames([locale],{type:'region'})]))
const countries=source.map(row=>({code:row.alpha_2,name:Object.fromEntries(locales.map(locale=>[locale,names[locale].of(row.alpha_2)]))})).sort((a,b)=>a.code.localeCompare(b.code))
const base=new URL('../../backend/app/data/',import.meta.url)
await mkdir(base,{recursive:true})
await writeFile(new URL('countries.json',base),JSON.stringify(countries,null,2)+'\n')
await writeFile(new URL('countries.source.json',base),JSON.stringify({url,sourceRevision:commit[0].sha,count:countries.length,localization:'ECMA-402 Intl.DisplayNames / Unicode CLDR',node:process.versions.node,icu:process.versions.icu,cldr:process.versions.cldr},null,2)+'\n')
console.log(`Generated ${countries.length} country/territory entries in four languages`)
