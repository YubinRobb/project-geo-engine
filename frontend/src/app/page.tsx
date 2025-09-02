import { redirect } from 'next/navigation'

export default function HomePage() {
  // Redirect to dashboard as per our routing strategy
  redirect('/dashboard')
}
