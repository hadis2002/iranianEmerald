<script setup lang="ts">
const {t}=useI18n(),{request}=useApi(),alerts=useAlert()
const rows=ref<any[]>([]),page=ref(1),more=ref(false),busy=ref(false),error=ref('')
const form=reactive({title:'',subject:'comparison',amount:'',currency:'IRR',unit:'per_item',minimum_quantity:'',observed_on:'',source_url:'',notes:''})
const reasons=reactive<Record<string,string>>({}),checked=reactive<Record<string,boolean>>({})
const titleInput=ref<HTMLInputElement|null>(null)
async function load(append=false){
  busy.value=true;error.value=''
  try{const result=await request<any>('/api/v1/admin/research',{query:{page:String(append?page.value+1:1)}});rows.value=append?[...rows.value,...result.items]:result.items;page.value=append?page.value+1:1;more.value=result.more}
  catch{error.value=t('errors.offline')}finally{busy.value=false}
}
async function save(){
  if(busy.value)return
  busy.value=true;error.value=''
  try{await request('/api/v1/admin/research',{method:'POST',body:{...form,minimum_quantity:form.minimum_quantity?Number(form.minimum_quantity):null}});alerts.toast(t('research.saved'));await load()}
  catch{error.value=t('research.failed')}finally{busy.value=false}
}
async function review(row:any,action:string){
  if(busy.value||!checked[row.id]||!reasons[row.id]?.trim())return
  busy.value=true;error.value=''
  try{await request('/api/v1/admin/research/'+row.id+'/review',{method:'POST',body:{revision:row.revision,action,reviewed:true,note:reasons[row.id]}});alerts.toast(t('research.saved'));await load()}
  catch(errorValue:any){error.value=t(errorValue.code==='conflict'?'errors.conflict':'research.failed')}finally{busy.value=false}
}
async function revise(row:any){for(const key of Object.keys(form) as (keyof typeof form)[])form[key]=String(row[key]??'');await nextTick();titleInput.value?.focus();titleInput.value?.scrollIntoView({block:'center'})}
onMounted(()=>load())
</script>
<template>
  <section class="card mt-8 p-5 sm:p-6 space-y-5" data-testid="pricing-research" :aria-busy="busy">
    <h2 class="font-display text-2xl">{{t('research.title')}}</h2>
    <p class="text-sm leading-7 text-[var(--muted)]">{{t('research.warning')}}</p>
    <form class="grid gap-3 md:grid-cols-2" @submit.prevent="save">
      <h3 class="md:col-span-2 font-semibold">{{t('research.new')}}</h3>
      <label>{{t('research.titleField')}}<input ref="titleInput" v-model="form.title" class="field" required minlength="4" maxlength="180" /></label>
      <label>{{t('research.subject')}}<select v-model="form.subject" class="field"><option v-for="value in ['product','packaging','comparison','shipping','fx']" :key="value" :value="value">{{t('research.'+value)}}</option></select></label>
      <label>{{t('research.amount')}}<input v-model="form.amount" class="field" type="number" required min="0.01" max="999999999999.99" step="0.01" inputmode="decimal" /></label>
      <label>{{t('research.currency')}}<select v-model="form.currency" class="field"><option v-for="value in ['IRR','USD','EUR','TRY','AED']" :key="value">{{value}}</option></select></label>
      <label>{{t('research.unit')}}<select v-model="form.unit" class="field"><option v-for="value in ['per_kg','per_item','per_shipment','per_unit']" :key="value" :value="value">{{t('research.'+value)}}</option></select></label>
      <label>{{t('research.minimum')}}<input v-model="form.minimum_quantity" class="field" type="number" min="1" max="1000000" step="1" /></label>
      <label>{{t('research.date')}}<input v-model="form.observed_on" class="field" type="date" required :max="new Date().toISOString().slice(0,10)" /></label>
      <label>{{t('research.source')}}<input v-model="form.source_url" class="field" type="url" required dir="ltr" maxlength="2000" /></label>
      <label class="md:col-span-2">{{t('research.notes')}}<textarea v-model="form.notes" class="field" required minlength="10" maxlength="2000" rows="3" /></label>
      <button class="btn btn-primary md:col-span-2" :disabled="busy">{{t('research.submit')}}</button>
    </form>
    <p v-if="error" role="alert">{{error}} <button type="button" class="underline" :disabled="busy" @click="load()">{{t('research.retry')}}</button></p>
    <p v-if="!rows.length&&!busy">{{t('research.empty')}}</p>
    <article v-for="row in rows" :key="row.id" class="border-t border-[var(--line)] pt-5 space-y-3" :data-research-id="row.id">
      <h3 class="font-semibold" dir="auto">{{row.title}}</h3>
      <p>{{t('research.'+row.subject)}} · <span dir="ltr">{{row.amount}} {{row.currency}}</span> / {{t('research.'+row.unit)}} · {{t('research.'+row.status)}}</p>
      <p>{{t('research.date')}}: <time>{{row.observed_on}}</time><span v-if="row.minimum_quantity"> · {{t('research.minimum')}}: {{row.minimum_quantity}}</span></p>
      <a :href="row.source_url" target="_blank" rel="noopener noreferrer" class="underline break-all" dir="ltr">{{row.source_url}}</a>
      <p class="text-sm whitespace-pre-wrap break-words" dir="auto">{{row.notes}}</p>
      <form v-if="row.status==='proposed'" class="grid gap-3" @submit.prevent="review(row,'approve')">
        <label>{{t('research.reviewNote')}}<textarea v-model="reasons[row.id]" required minlength="4" maxlength="2000" class="field" rows="2" /></label>
        <label class="flex items-start gap-2"><input v-model="checked[row.id]" type="checkbox" required class="mt-1" />{{t('research.reviewed')}}</label>
        <div class="flex flex-wrap gap-2"><button class="btn btn-primary" :disabled="busy||!checked[row.id]||!reasons[row.id]?.trim()">{{t('research.approve')}}</button><button type="button" class="btn btn-ghost" :disabled="busy||!checked[row.id]||(reasons[row.id]?.trim().length||0)<4" @click="review(row,'reject')">{{t('research.reject')}}</button></div>
      </form>
      <p v-if="row.review" class="text-sm" dir="auto">{{t('research.review')}}: {{row.review.at}} · {{row.review.note}}</p>
      <button type="button" class="btn btn-ghost" :disabled="busy" @click="revise(row)">{{t('research.clone')}}</button>
    </article>
    <button v-if="more" type="button" class="btn btn-ghost" :disabled="busy" @click="load(true)">{{t('research.more')}}</button>
  </section>
</template>
