import { useEffect, useRef } from 'react'

export function useScrollReveal(deps = []) {
  const observerRef = useRef(null)

  useEffect(() => {
    if (observerRef.current) {
      observerRef.current.disconnect()
    }

    observerRef.current = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible')
          }
        })
      },
      { threshold: 0.1, rootMargin: '0px 0px -50px 0px' }
    )

    // Small delay to ensure DOM is ready after view transitions
    const timer = setTimeout(() => {
      document.querySelectorAll('.reveal').forEach((el) => {
        observerRef.current?.observe(el)
      })
    }, 50)

    return () => {
      clearTimeout(timer)
      observerRef.current?.disconnect()
    }
  }, deps)
}
