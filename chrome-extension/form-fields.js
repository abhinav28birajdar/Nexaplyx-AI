// Chrome serializes this function into the active tab's isolated world.
export function fillApplicationFields(expectedUrl, action, data) {
  if (location.href !== expectedUrl || document.querySelector('input[type=password], input[autocomplete="one-time-code"], iframe[src*="captcha" i]')) return 0
  const labelOf = el => (el.getAttribute('aria-label') ||
    (el.getAttribute('aria-labelledby') || '').split(/\s+/).map(id => document.getElementById(id)?.textContent).filter(Boolean).join(' ') ||
    Array.from(el.labels || [], label => label.textContent).join(' ')).toLowerCase().replace(/[\s*]+/g, ' ').trim()
  const visible = el => el.checkVisibility({ visibilityProperty: true, opacityProperty: true })
  const containers = [...document.querySelectorAll('form,[role="form"]')]
  const roots = containers.length ? containers : [...document.querySelectorAll('main,[role="main"]')]
  const forms = roots.filter(form => {
    const controls = [...form.querySelectorAll('button,[role="button"],input[type=submit],input[type=file]')]
    const names = controls.filter(visible).map(el => (el.innerText || el.value || el.getAttribute('aria-label') || '').trim())
    const wizard = [...form.querySelectorAll('h1,h2,[role="heading"]')].some(h => visible(h) &&
      /^(?:job application|apply (?:for|to) .+|my (?:information|experience)|application questions|personal information)$/i.test(h.innerText.trim()))
    return names.some(name => /^(submit (?:my |your )?application|send application)$/i.test(name)) ||
      (wizard && names.some(name => /^(?:next(?: step)?|continue|save and continue)$/i.test(name))) ||
      (containers.length > 0 && controls.some(el => el.type === 'file' && /resume|résumé|curriculum vitae/i.test(labelOf(el) || el.name)))
  })
  if (forms.length !== 1) return 0
  if (action === 'form-resume') {
    const fields = [...forms[0].querySelectorAll('input[type=file]')].filter(el => {
      const label = (labelOf(el) || el.name)
        .toLowerCase().replace(/[*\s_-]+/g, ' ').trim()
      const types = el.accept.toLowerCase().split(',').map(type => type.trim())
      return /^(?:upload |attach )?(?:your )?(?:resume|résumé|cv)(?: pdf)?$/.test(label) &&
        (!el.accept || types.some(type => ['.pdf', 'application/pdf', 'application/*', '*/*'].includes(type)))
    })
    if (fields.length !== 1 || fields[0].disabled || fields[0].files.length) return 0
    const file = new File([Uint8Array.from(atob(data.pdf), char => char.charCodeAt(0))], data.name, { type: 'application/pdf' })
    const transfer = new DataTransfer()
    transfer.items.add(file)
    fields[0].files = transfer.files
    fields[0].dispatchEvent(new Event('input', { bubbles: true }))
    fields[0].dispatchEvent(new Event('change', { bubbles: true }))
    return 1
  }
  const contact = data
  const labels = action === 'form-profile' ? { city:'city', country:'country', 'country of residence':'country',
    'current company':'current_company', 'current employer':'current_company', 'current job title':'current_title',
    'current title':'current_title', school:'school', university:'school', degree:'degree', 'field of study':'field_of_study',
    linkedin:'linkedin','linkedin profile':'linkedin','linkedin url':'linkedin', github:'github','github url':'github',
    portfolio:'portfolio','portfolio url':'portfolio' } : { 'full name': 'name', 'applicant name': 'name', 'first name': 'first_name',
    'given name': 'first_name', 'last name': 'last_name', 'family name': 'last_name',
    'email': 'email', 'email address': 'email', 'phone': 'phone', 'phone number': 'phone' }
  const matches = new Map()
  for (const field of forms[0].querySelectorAll('input')) {
    if (!['email','text','tel','url'].includes(field.type) || field.disabled || field.readOnly || !visible(field)) continue
    const label = labelOf(field)
    const key = Object.hasOwn(labels, label) ? labels[label] : null
    if (key && contact[key]) matches.set(key, matches.has(key) ? null : field)
  }
  let count = 0
  for (const [key, field] of matches) {
    if (!field || field.value || !field.isConnected || location.href !== expectedUrl) continue
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(field, contact[key])
    field.dispatchEvent(new Event('input', { bubbles: true }))
    field.dispatchEvent(new Event('change', { bubbles: true }))
    if (field.value === contact[key]) count++
  }
  return count
}
