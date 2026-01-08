"use client"

import { useState, useEffect } from "react"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "./ui/dialog"
import { Button } from "./ui/button"
import { Loader2, CreditCard, Shield, CheckCircle, ExternalLink } from "lucide-react"
import { useToast } from "../hooks/use-toast"
import { initiatePayment } from "./lib/api"

interface PaymentModalProps {
  bookingId: number
  amount: number
  sessionName: string
  onSuccess: () => void
  onCancel: () => void
  open: boolean
}

export function PaymentModal({
  bookingId,
  amount,
  sessionName,
  onSuccess,
  onCancel,
  open
}: PaymentModalProps) {
  const [loading, setLoading] = useState(false)
  const [paymentUrl, setPaymentUrl] = useState<string | null>(null)
  const [paymentId, setPaymentId] = useState<string | null>(null)
  const { toast } = useToast()

  useEffect(() => {
    if (open && bookingId) {
      // Reset state when modal opens
      setPaymentUrl(null)
      setPaymentId(null)
      setLoading(false)
      initiatePaymentProcess()
    }
  }, [open, bookingId])

  const initiatePaymentProcess = async () => {
    setLoading(true)
    try {
      console.log("Initiating payment for booking:", bookingId)
      
      // Use your existing API function
      const paymentData = await initiatePayment({
        booking_id: bookingId,
        return_url: `${window.location.origin}/booking/success?booking=${bookingId}`,
        cancel_url: `${window.location.origin}/booking/cancel?booking=${bookingId}`
      })
      
      console.log("Payment data received:", paymentData)
      setPaymentUrl(paymentData.payment_url)
      setPaymentId(paymentData.payment_id)
      
      // Show success message
      toast({
        title: "Payment Ready",
        description: "Click the button below to proceed to secure payment.",
      })
      
    } catch (error: any) {
      console.error("Payment initiation error:", error)
      toast({
        title: "Payment Error",
        description: error.response?.data?.detail || "Failed to initiate payment",
        variant: "destructive"
      })
      // Close modal on error
      setTimeout(() => {
        onCancel()
      }, 2000)
    } finally {
      setLoading(false)
    }
  }

  const handleProceedToPayment = () => {
    if (paymentUrl) {
      // Open in new tab
      window.open(paymentUrl, "_blank")
      
      // Show success message
      toast({
        title: "Redirecting to Payment",
        description: "You are being redirected to PayFast secure payment gateway.",
      })
      
      // Close modal after a delay
      setTimeout(() => {
        onSuccess()
      }, 1000)
    }
  }

  const handleCancel = () => {
    console.log("Payment modal cancelled")
    onCancel()
  }

  if (!open) {
    return null
  }

  return (
    <Dialog open={open} onOpenChange={(open) => {
      console.log("Payment modal onOpenChange:", open)
      if (!open) handleCancel()
    }}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle className="text-xl flex items-center gap-2">
            <CreditCard className="h-5 w-5" />
            Secure Payment
          </DialogTitle>
        </DialogHeader>

        <div className="space-y-4">
          {/* Payment Details */}
          <div className="bg-slate-50 p-4 rounded-lg space-y-3">
            <div className="flex justify-between">
              <span className="text-slate-600">Session:</span>
              <span className="font-medium text-right">{sessionName}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-600">Amount:</span>
              <span className="text-xl font-bold text-green-600">
                R{amount.toFixed(2)}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-600">Booking ID:</span>
              <span className="font-mono text-sm bg-slate-100 px-2 py-1 rounded">
                #{bookingId}
              </span>
            </div>
            {paymentId && (
              <div className="flex justify-between">
                <span className="text-slate-600">Payment ID:</span>
                <span className="font-mono text-sm bg-blue-100 px-2 py-1 rounded">
                  {paymentId}
                </span>
              </div>
            )}
          </div>

          {/* Security Info */}
          <div className="flex items-start gap-3 p-3 bg-blue-50 rounded-lg">
            <Shield className="h-5 w-5 text-blue-500 mt-0.5 flex-shrink-0" />
            <div className="text-sm">
              <p className="font-medium text-blue-800">Secure Payment Processing</p>
              <p className="text-blue-600 mt-1">
                You will be redirected to PayFast, South Africa's leading secure payment gateway.
                Your payment information is encrypted and never stored on our servers.
              </p>
            </div>
          </div>

          {/* Loading State */}
          {loading && (
            <div className="text-center py-4">
              <Loader2 className="h-8 w-8 animate-spin mx-auto text-blue-500" />
              <p className="mt-2 text-slate-600">Preparing secure payment link...</p>
            </div>
          )}

          {/* Payment Ready State */}
          {paymentUrl && !loading && (
            <div className="space-y-3">
              <div className="text-center p-3 bg-green-50 rounded-lg border border-green-200">
                <CheckCircle className="h-10 w-10 text-green-500 mx-auto mb-2" />
                <p className="font-medium text-green-800">Payment Link Ready</p>
                <p className="text-sm text-green-600 mt-1">
                  Click below to proceed to the secure payment gateway
                </p>
              </div>
              
              <Button
                onClick={handleProceedToPayment}
                className="w-full bg-green-600 hover:bg-green-700 h-12 text-lg"
                size="lg"
              >
                <ExternalLink className="mr-2 h-5 w-5" />
                Proceed to Secure Payment
              </Button>
              
              <p className="text-xs text-slate-500 text-center">
                You will be redirected to PayFast in a new tab
              </p>
            </div>
          )}

          {/* Error or No Payment URL */}
          {!paymentUrl && !loading && (
            <div className="text-center py-4">
              <p className="text-slate-600">Unable to create payment link</p>
              <p className="text-sm text-slate-500 mt-1">
                Please try again or contact support
              </p>
            </div>
          )}

          {/* Cancel Button - Only show if payment not initiated */}
          {(!paymentUrl || loading) && (
            <Button
              type="button"
              variant="outline"
              onClick={handleCancel}
              className="w-full"
              disabled={loading}
            >
              Cancel Payment
            </Button>
          )}

          {/* Back button when payment is ready */}
          {paymentUrl && !loading && (
            <Button
              type="button"
              variant="outline"
              onClick={handleCancel}
              className="w-full"
            >
              Go Back
            </Button>
          )}
        </div>
      </DialogContent>
    </Dialog>
  )
}