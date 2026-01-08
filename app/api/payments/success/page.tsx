// app/payment/success/page.tsx
"use client"

import { useEffect, useState } from "react"
import { useSearchParams } from "next/navigation"
import Link from "next/link"
import { Button } from "@/app/components/ui/button"
import { CheckCircle, Mail, Calendar, User, Clock } from "lucide-react"

export default function PaymentSuccessPage() {
  const searchParams = useSearchParams()
  const bookingId = searchParams.get("booking")
  const [booking, setBooking] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (bookingId) {
      fetchBookingStatus()
    } else {
      setError("No booking ID provided")
      setLoading(false)
    }
  }, [bookingId])

  const fetchBookingStatus = async () => {
    try {
      // Option 1: Call your Next.js API route (recommended)
      const response = await fetch(`/api/bookings/${bookingId}/status`)
      
      // Option 2: Direct call to backend (if CORS is configured)
      // const response = await fetch(`${process.env.NEXT_PUBLIC_BACKEND_URL}/api/v1/payments/${bookingId}/status`)
      
      if (!response.ok) {
        throw new Error(`Failed to fetch booking: ${response.status}`)
      }
      
      const data = await response.json()
      setBooking(data)
    } catch (error) {
      console.error("Failed to fetch booking:", error)
      setError("Unable to load booking details. Please check your dashboard.")
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600 mx-auto"></div>
          <p className="mt-4 text-slate-600">Verifying your payment...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center p-4">
        <div className="max-w-md w-full bg-white rounded-2xl shadow-xl p-8 text-center">
          <div className="mx-auto w-20 h-20 bg-red-100 rounded-full flex items-center justify-center mb-6">
            <CheckCircle className="h-12 w-12 text-red-600" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900 mb-4">Error Loading Details</h1>
          <p className="text-slate-600 mb-6">{error}</p>
          <Button asChild className="w-full">
            <Link href="/dashboard/bookings">Go to Dashboard</Link>
          </Button>
        </div>
      </div>
    )
  }

  // Format date for display
  const formatDate = (dateString: string) => {
    if (!dateString) return "Not available"
    const date = new Date(dateString)
    return date.toLocaleDateString("en-ZA", {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-green-50 to-white flex items-center justify-center p-4">
      <div className="max-w-md w-full bg-white rounded-2xl shadow-xl p-8 text-center">
        {/* Success Icon */}
        <div className="mx-auto w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mb-6">
          <CheckCircle className="h-12 w-12 text-green-600" />
        </div>

        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Payment Successful!
        </h1>
        
        <p className="text-slate-600 mb-8">
          Thank you for your payment. Your booking has been confirmed.
        </p>

        {booking && (
          <div className="bg-slate-50 rounded-xl p-6 mb-8 space-y-4 text-left">
            <div className="flex items-center gap-3">
              <Calendar className="h-5 w-5 text-slate-500 flex-shrink-0" />
              <div>
                <p className="text-sm text-slate-500">Booking Reference</p>
                <p className="font-mono font-bold text-lg">
                  {booking.payment_reference || `BOOK-${bookingId}`}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <User className="h-5 w-5 text-slate-500 flex-shrink-0" />
              <div>
                <p className="text-sm text-slate-500">Amount Paid</p>
                <p className="text-xl font-bold text-green-600">
                  R{booking.amount?.toFixed(2) || "0.00"}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <Clock className="h-5 w-5 text-slate-500 flex-shrink-0" />
              <div>
                <p className="text-sm text-slate-500">Payment Date</p>
                <p className="font-medium">
                  {formatDate(booking.paid_at)}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <Mail className="h-5 w-5 text-slate-500 flex-shrink-0" />
              <div>
                <p className="text-sm text-slate-500">Confirmation</p>
                <p className="font-medium">
                  A confirmation email has been sent to your inbox
                </p>
              </div>
            </div>

            {/* Payment Status Badge */}
            <div className="mt-4 pt-4 border-t border-slate-200">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-green-100 text-green-800">
                <CheckCircle className="h-4 w-4" />
                <span className="text-sm font-medium">
                  {booking.payment_status === "COMPLETE" ? "Payment Completed" : booking.payment_status}
                </span>
              </div>
            </div>
          </div>
        )}

        <div className="space-y-4">
          <Button asChild className="w-full bg-green-600 hover:bg-green-700 text-white">
            <Link href="/dashboard/bookings">
              View My Bookings
            </Link>
          </Button>
          
          <Button asChild variant="outline" className="w-full">
            <Link href="/sessions">
              Book Another Session
            </Link>
          </Button>
          
          <Button asChild variant="ghost" className="w-full">
            <a href="/" className="text-slate-600">
              Return to Home
            </a>
          </Button>
        </div>

        <p className="mt-8 text-sm text-slate-500">
          Need help? Contact support at support@cubetutoring.co.za
        </p>
      </div>
    </div>
  )
}