import { createContext, useContext, useState, useEffect } from 'react'

const ThemeContext = createContext()

export function ThemeProvider({ children }) {
  // Aplikasi dikunci menggunakan tema terang (light mode) saja
  const theme = 'light'
  const isDark = false

  useEffect(() => {
    localStorage.setItem('app_theme', 'light')
    document.documentElement.classList.remove('dark')
  }, [])

  const toggleTheme = () => {}

  return (
    <ThemeContext.Provider value={{ theme, isDark, toggleTheme }}>
      {children}
    </ThemeContext.Provider>
  )
}

export function useTheme() {
  const ctx = useContext(ThemeContext)
  if (!ctx) throw new Error('useTheme harus digunakan di dalam ThemeProvider')
  return ctx
}
