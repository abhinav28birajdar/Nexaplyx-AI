// Chrome serializes this function into the active tab's isolated world.
export function fillApplicationFields(expectedUrl, action, data) {
  if (location.href !== expectedUrl || document.querySelector('input[type=password], input[autocomplete="one-time-code"], iframe[src*="captcha" i]')) return 0
  const forms = [...document.forms].filter(form =>
    [...form.querySelectorAll('button,input[type=submit],input[type=file]')].some(el =>
      /submit (?:my |your )?application|send application/i.test(el.textContent || el.value || '') ||
      (el.type === 'file' && /resume|résumé|curriculum vitae/i.test(el.name + ' ' + el.id))))
  if (forms.length !== 1) return 0
  if (action === 'form-resume') {
    const fields = [...forms[0].querySelectorAll('input[type=file]')].filter(el => {
      const label = (el.getAttribute('aria-label') || [...el.labels].map(l => l.textContent).join(' ') || el.name)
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
  const labels = { 'full name': 'name', 'applicant name': 'name', 'first name': 'first_name',
    'given name': 'first_name', 'last name': 'last_name', 'family name': 'last_name',
    'email': 'email', 'email address': 'email', 'phone': 'phone', 'phone number': 'phone' }
  const matches = new Map()
  for (const field of forms[0].querySelectorAll('input')) {
    if (!['email','text','tel'].includes(field.type) || field.disabled || field.readOnly ||
        !field.checkVisibility({ visibilityProperty: true, opacityProperty: true })) continue
    const label = (field.getAttribute('aria-label') || [...field.labels].map(l => l.textContent).join(' ') || '')
      .toLowerCase().replace(/[*\s]+/g, ' ').trim()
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
