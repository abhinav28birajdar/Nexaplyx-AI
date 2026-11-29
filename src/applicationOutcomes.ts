export const outcomeLabels = {
  submitted: 'Submitted', shortlisted: 'Shortlisted', interview: 'Interview',
  offer: 'Offer', rejected: 'Rejected',
} as const

export type ApplicationOutcome = keyof typeof outcomeLabels
