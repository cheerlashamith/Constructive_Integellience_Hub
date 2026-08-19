import { createClient } from 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js/+esm'

const supabaseUrl = 'https://pprhoevhbpjiucubsmlw.supabase.co'
const supabaseKey = 'sb_publishable_gejpN-iGtqsKYwo8Aq8PVQ_zpnOd-ZT'

export const supabase = createClient(supabaseUrl, supabaseKey)

// Utility to check session and redirect if not logged in
export async function requireAuth() {
    try {
        const { data: { session }, error } = await supabase.auth.getSession()
        if (!error && session) {
            return session
        }
    } catch (err) {
        console.warn('Supabase getSession failed:', err)
    }

    const guestSession = localStorage.getItem('cih_guest_session')
    if (guestSession) {
        try {
            return JSON.parse(guestSession)
        } catch (e) {}
    }

    if (!window.location.pathname.endsWith('/index.html') && !window.location.pathname.endsWith('/landing.html')) {
        window.location.replace('index.html')
    }
    return null
}

export async function getAccessToken() {
    const session = await requireAuth()
    return session?.access_token || null
}

export async function authenticatedFetch(url, options = {}) {
    const token = await getAccessToken()
    const headers = new Headers(options.headers || {})
    if (token) {
        headers.set('Authorization', `Bearer ${token}`)
    }
    return fetch(url, { ...options, headers })
}

export async function getCurrentUserProfile() {
    const guestSession = localStorage.getItem('cih_guest_session')
    if (guestSession) {
        try {
            return JSON.parse(guestSession).user
        } catch (e) {}
    }
    try {
        const response = await authenticatedFetch('/api/auth/me')
        if (response.ok) return response.json()
    } catch (e) {}
    return { email: 'demo@cih-platform.com', is_admin: false, admin_configured: false }
}
