/**
 * Utility to generate and trigger download of an .ics (iCalendar) file
 * for Femora AI Smart Schedule focus blocks.
 */

function formatDateToICS(date) {
  const year = date.getUTCFullYear()
  const month = String(date.getUTCMonth() + 1).padStart(2, '0')
  const day = String(date.getUTCDate()).padStart(2, '0')
  const hours = String(date.getUTCHours()).padStart(2, '0')
  const minutes = String(date.getUTCMinutes()).padStart(2, '0')
  const seconds = String(date.getUTCSeconds()).padStart(2, '0')
  return `${year}${month}${day}T${hours}${minutes}${seconds}Z`
}

function parseTimeStringToTodayDate(timeStr) {
  // Example timeStr: "9:00 AM", "10:30 AM", "1:00 PM", "3:00 PM"
  const now = new Date()
  const match = timeStr.match(/(\d+):(\d+)\s*(AM|PM)/i)
  if (!match) return now

  let hours = parseInt(match[1], 10)
  const minutes = parseInt(match[2], 10)
  const ampm = match[3].toUpperCase()

  if (ampm === 'PM' && hours < 12) hours += 12
  if (ampm === 'AM' && hours === 12) hours = 0

  const targetDate = new Date(now)
  targetDate.setHours(hours, minutes, 0, 0)
  return targetDate
}

export function downloadICS(phaseName, scheduleItems) {
  const now = new Date()
  const timestamp = formatDateToICS(now)

  let icsContent = [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    'PRODID:-//Femora AI//Neurochemical Digital Twin Schedule//EN',
    'CALSCALE:GREGORIAN',
    'METHOD:PUBLISH',
    'X-WR-CALNAME:Femora AI - Focus Windows',
    'X-WR-TIMEZONE:UTC'
  ]

  scheduleItems.forEach((item, idx) => {
    const startDate = parseTimeStringToTodayDate(item.time)
    // Duration: 60 minutes
    const endDate = new Date(startDate.getTime() + 60 * 60 * 1000)

    const dtStart = formatDateToICS(startDate)
    const dtEnd = formatDateToICS(endDate)

    const summary = `[Femora AI] ${item.task} (${item.label})`
    const description = `Femora AI Neuro-Twin Dynamic Focus Block\\nPhase: ${phaseName} Phase\\nOptimal Cognitive Window: ${item.label}\\nZero-Knowledge Privacy Verified.`

    icsContent.push(
      'BEGIN:VEVENT',
      `UID:femora-${Date.now()}-${idx}@femora.ai`,
      `DTSTAMP:${timestamp}`,
      `DTSTART:${dtStart}`,
      `DTEND:${dtEnd}`,
      `SUMMARY:${summary}`,
      `DESCRIPTION:${description}`,
      'STATUS:CONFIRMED',
      'TRANSP:OPAQUE',
      'END:VEVENT'
    )
  })

  icsContent.push('END:VCALENDAR')

  const blob = new Blob([icsContent.join('\r\n')], { type: 'text/calendar;charset=utf-8' })
  const url = URL.createObjectURL(blob)

  const a = document.createElement('a')
  a.href = url
  a.download = `Femora_Smart_Schedule_${phaseName.replace(/\s+/g, '_')}.ics`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}
