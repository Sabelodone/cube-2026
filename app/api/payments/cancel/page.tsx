// app/payment/cancel/page.tsx
"use client"

import Link from "next/link"
import { Button } from "@/app/components/ui/button"
import { XCircle } from "lucide-react"

export default function PaymentCancelPage() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-red-50 to-white flex items-center justify-center p-4">
      <div className="max-w-md w-full bg-white rounded-2xl shadow-xl p-8 text-center">
        <div className="mx-auto w-20 h-20 bg-red-100 rounded-full flex items-center justify-center mb-6">
          <XCircle className="h-12 w-12 text-red-600" />
        </div>

        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Payment Cancelled
        </h1>
        
        <p className="text-slate-600 mb-6">
          Your payment was cancelled. No charges have been made to your account.
        </p>

        <div className="space-y-4">
          <Button asChild className="w-full">
            <Link href="/sessions">
              Try Again
            </Link>
          </Button>
          
          <Button asChild variant="outline" className="w-full">
            <Link href="/dashboard/bookings">
              View My Bookings
            </Link>
          </Button>
          
          <Button asChild variant="ghost" className="w-full">
            <Link href="/">
              Return to Home
            </Link>
          </Button>
        </div>

        <p className="mt-8 text-sm text-slate-500">
          Need help? Contact support at support@cubetutoring.co.za
        </p>
      </div>
    </div>
  )
}