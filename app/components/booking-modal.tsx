"use client"

import { useState, useEffect } from "react"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "./ui/dialog"
import { Button } from "./ui/button"
import { Input } from "./ui/input"
import { Label } from "./ui/label"
import { Loader2, Calendar, User, Mail, Phone, BookOpen, GraduationCap, CreditCard, ArrowRight } from "lucide-react"
import { PaymentModal } from "./payment-modal"
import { useToast } from "../hooks/use-toast"

interface BookingModalProps {
  session: {
    id: number
    subject: string
    grade: number
    start_time: string
    tutor_name: string
    price: number
    session_type: string
  } | null
  loading: boolean
  onSubmit: (data: {
    student_name: string;
    student_email: string;
    student_phone?: string;
  }) => Promise<{ success: boolean; bookingId?: number; message?: string }>
  onClose: () => void
  showModal: boolean
}

export function BookingModal({
  session,
  loading,
  onSubmit,
  onClose,
  showModal,
}: BookingModalProps) {
  const [formData, setFormData] = useState({
    student_name: "",
    student_email: "",
    student_phone: "",
  })
  const [showPayment, setShowPayment] = useState(false)
  const [createdBookingId, setCreatedBookingId] = useState<number | null>(null)
  const [isCreatingBooking, setIsCreatingBooking] = useState(false)
  const { toast } = useToast()

  // DEBUG: Add this useEffect to log props
  useEffect(() => {
    console.log("🔍 BookingModal Props:", {
      showModal,
      hasSession: !!session,
      sessionId: session?.id,
      sessionSubject: session?.subject,
      loading,
      showPayment
    });
    
    if (showModal && session) {
      console.log("🎯 Modal SHOULD be visible now!");
      console.log("Session details:", session);
    }
    
    if (showModal && !session) {
      console.log("⚠️ Warning: showModal is true but session is null!");
    }
  }, [showModal, session, loading, showPayment]);

  // Reset form when modal opens
  useEffect(() => {
    if (showModal && session) {
      console.log("📱 BookingModal - Opening modal for session:", session.id)
      setFormData({
        student_name: "",
        student_email: "",
        student_phone: "",
      })
      setShowPayment(false)
      setCreatedBookingId(null)
      setIsCreatingBooking(false)
    }
  }, [showModal, session])

  // FIX: Only close if showPayment is false
  const handleDialogClose = (open: boolean) => {
    console.log("❌ Dialog close triggered, open:", open, "showPayment:", showPayment);
    if (!open && !showPayment) {
      onClose()
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!session) {
      toast({
        title: "Error",
        description: "No session selected",
        variant: "destructive"
      })
      return
    }
    
    console.log("📤 Submitting booking form:", formData)
    console.log("📤 Session info - ID:", session.id, "Subject:", session.subject, "Grade:", session.grade)
    
    // Validate form
    if (!formData.student_name.trim()) {
      toast({
        title: "Error",
        description: "Please enter your name",
        variant: "destructive"
      })
      return
    }
    
    if (!formData.student_email.trim() || !formData.student_email.includes('@')) {
      toast({
        title: "Error",
        description: "Please enter a valid email address",
        variant: "destructive"
      })
      return
    }
    
    setIsCreatingBooking(true)
    
    try {
      const result = await onSubmit({
        student_name: formData.student_name.trim(),
        student_email: formData.student_email.trim(),
        student_phone: formData.student_phone?.trim() || undefined,
      })
      
      console.log("✅ Booking result:", result)
      
      if (result.success && result.bookingId) {
        setCreatedBookingId(result.bookingId)
        
        // Show success toast
        toast({
          title: "Booking Created!",
          description: "Your booking has been created. Proceeding to payment...",
        })
        
        // Switch to payment modal after a brief delay
        setTimeout(() => {
          setShowPayment(true)
        }, 100)
      } else {
        toast({
          title: "Error",
          description: result.message || "Failed to create booking",
          variant: "destructive"
        })
      }
    } catch (error: any) {
      console.error('❌ Booking error:', error)
      
      // Show detailed error message
      let errorMessage = "Failed to create booking. Please try again.";
      
      if (error.response?.data?.detail) {
        if (Array.isArray(error.response.data.detail)) {
          errorMessage = error.response.data.detail
            .map((err: any) => {
              const field = err.loc?.join('.') || 'field';
              return `${field}: ${err.msg}`;
            })
            .join(', ');
        } else {
          errorMessage = error.response.data.detail;
        }
      } else if (error.response?.data) {
        const data = error.response.data;
        if (typeof data === 'string') {
          errorMessage = data;
        } else if (data.message) {
          errorMessage = data.message;
        } else {
          errorMessage = JSON.stringify(data, null, 2);
        }
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      toast({
        title: "Booking Failed",
        description: errorMessage,
        variant: "destructive"
      })
    } finally {
      setIsCreatingBooking(false)
    }
  }

  const handlePaymentSuccess = () => {
    console.log("💳 Payment successful")
    setShowPayment(false)
    onClose()
    toast({
      title: "Success!",
      description: "Payment completed successfully. Check your email for confirmation.",
    })
  }

  const handlePaymentCancel = () => {
    console.log("❌ Payment cancelled")
    setShowPayment(false)
    toast({
      title: "Payment Cancelled",
      description: "Your payment was cancelled. You can try again later.",
      variant: "default"
    })
  }

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleDateString("en-ZA", {
        weekday: "long",
        day: "numeric",
        month: "long",
        year: "numeric",
      })
    } catch (e) {
      return "Invalid date"
    }
  }

  const formatTime = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleTimeString("en-ZA", {
        hour: "2-digit",
        minute: "2-digit",
      })
    } catch (e) {
      return "Invalid time"
    }
  }

  // SIMPLE TEST VERSION - Use this to test if modal works at all
  const useSimpleModal = false; // Set to true to test with simple modal
  
  if (useSimpleModal) {
    return (
      <>
        {showModal && session && (
          <div style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: 'rgba(0,0,0,0.5)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 9999
          }}>
            <div style={{
              background: 'white',
              padding: '20px',
              borderRadius: '8px',
              maxWidth: '500px',
              width: '100%'
            }}>
              <h2 style={{ color: 'red', fontWeight: 'bold' }}>TEST MODAL - IT'S WORKING!</h2>
              <p>Session: {session.subject}</p>
              <p>Grade: {session.grade}</p>
              <p>Price: R{session.price.toFixed(2)}</p>
              <p>Tutor: {session.tutor_name}</p>
              <button 
                onClick={onClose}
                style={{
                  background: 'red',
                  color: 'white',
                  padding: '10px 20px',
                  border: 'none',
                  borderRadius: '4px',
                  marginTop: '20px'
                }}
              >
                Close Modal
              </button>
            </div>
          </div>
        )}
      </>
    );
  }

  return (
    <>
      {/* Booking Modal - Only show when we have a session AND not showing payment */}
      {session && (
        <Dialog open={showModal && !showPayment} onOpenChange={handleDialogClose}>
          <DialogContent className="sm:max-w-[550px] max-h-[90vh] overflow-y-auto z-50">
            <DialogHeader>
              <DialogTitle className="text-2xl flex items-center gap-2">
                <CreditCard className="w-6 h-6" />
                Complete Your Booking
              </DialogTitle>
            </DialogHeader>

            <div className="space-y-6">
              {/* Session Info */}
              <div className="p-4 bg-gradient-to-r from-blue-50 to-slate-50 rounded-xl border border-blue-100 space-y-3">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="font-bold text-xl text-slate-900">
                      {session.subject} – Grade {session.grade}
                    </h3>
                    <p className="text-sm text-slate-600 mt-1">
                      {session.session_type === "group" ? "Group Class" : "1-on-1 Private Session"}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-2xl font-bold text-primary">R{session.price.toFixed(2)}</p>
                    <p className="text-xs text-slate-500">
                      {session.session_type === "group" ? "/month" : "/hour"}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-4 text-sm text-slate-600">
                  <div className="flex items-center gap-2">
                    <Calendar className="w-4 h-4" />
                    {formatDate(session.start_time)} at{" "}
                    {formatTime(session.start_time)}
                  </div>

                  <div className="flex items-center gap-2">
                    <User className="w-4 h-4" />
                    <span className="font-medium">Tutor:</span> {session.tutor_name}
                  </div>
                </div>
                
                {/* Subject and Grade Display */}
                <div className="grid grid-cols-2 gap-4 pt-3">
                  <div className="space-y-2">
                    <div className="flex items-center gap-2 text-sm">
                      <BookOpen className="w-4 h-4 text-blue-600" />
                      <span className="font-medium text-slate-700">Subject</span>
                    </div>
                    <div className="p-3 bg-white border-2 border-blue-100 rounded-lg text-center font-bold text-blue-800">
                      {session.subject}
                    </div>
                  </div>
                  
                  <div className="space-y-2">
                    <div className="flex items-center gap-2 text-sm">
                      <GraduationCap className="w-4 h-4 text-green-600" />
                      <span className="font-medium text-slate-700">Grade</span>
                    </div>
                    <div className="p-3 bg-white border-2 border-green-100 rounded-lg text-center font-bold text-green-800">
                      Grade {session.grade}
                    </div>
                  </div>
                </div>

                <div className="pt-3 border-t border-blue-200">
                  <p className="text-sm text-slate-600">
                    <span className="font-medium">Note:</span> Subject and grade are determined by the session you selected.
                  </p>
                </div>
              </div>

              {/* Booking Form */}
              <div className="space-y-6">
                <div className="space-y-2">
                  <h3 className="font-bold text-lg flex items-center gap-2">
                    <User className="w-5 h-5 text-primary" />
                    Your Information
                  </h3>
                  <p className="text-sm text-slate-600">
                    Please provide your details to complete the booking
                  </p>
                </div>
                
                <form onSubmit={handleSubmit} className="space-y-5">
                  {/* Form fields remain the same */}
                  <div className="space-y-3">
                    <Label htmlFor="name" className="flex items-center gap-2 text-slate-700 font-medium">
                      <User className="w-4 h-4" />
                      Full Name *
                    </Label>
                    <Input
                      id="name"
                      placeholder="John Doe"
                      value={formData.student_name}
                      onChange={(e) =>
                        setFormData({
                          ...formData,
                          student_name: e.target.value,
                        })
                      }
                      required
                      disabled={loading || isCreatingBooking}
                      className="h-12"
                    />
                  </div>

                  <div className="space-y-3">
                    <Label htmlFor="email" className="flex items-center gap-2 text-slate-700 font-medium">
                      <Mail className="w-4 h-4" />
                      Email Address *
                    </Label>
                    <Input
                      id="email"
                      type="email"
                      placeholder="john@example.com"
                      value={formData.student_email}
                      onChange={(e) =>
                        setFormData({
                          ...formData,
                          student_email: e.target.value,
                        })
                      }
                      required
                      disabled={loading || isCreatingBooking}
                      className="h-12"
                    />
                  </div>

                  <div className="space-y-3">
                    <Label htmlFor="phone" className="flex items-center gap-2 text-slate-700 font-medium">
                      <Phone className="w-4 h-4" />
                      Phone Number (Optional)
                    </Label>
                    <Input
                      id="phone"
                      type="tel"
                      placeholder="+27123456789"
                      value={formData.student_phone}
                      onChange={(e) =>
                        setFormData({
                          ...formData,
                          student_phone: e.target.value,
                        })
                      }
                      disabled={loading || isCreatingBooking}
                      className="h-12"
                    />
                    <p className="text-xs text-slate-500">
                      South African format: +27XXXXXXXXX
                    </p>
                  </div>

                  <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
                    <p className="text-sm text-blue-800">
                      <strong>Note:</strong> You're booking for 
                      <strong> {session.subject} - Grade {session.grade}</strong>. 
                      The session ID ({session.id}) and other details are automatically included.
                    </p>
                  </div>

                  <div className="flex gap-3 pt-4">
                    <Button
                      type="button"
                      variant="outline"
                      onClick={onClose}
                      className="flex-1 h-12"
                      disabled={loading || isCreatingBooking}
                    >
                      Cancel
                    </Button>

                    <Button
                      type="submit"
                      className="flex-1 h-12 bg-gradient-to-r from-primary to-primary/90 hover:from-primary/90 hover:to-primary"
                      disabled={
                        loading ||
                        isCreatingBooking ||
                        !formData.student_name.trim() ||
                        !formData.student_email.trim()
                      }
                    >
                      {isCreatingBooking ? (
                        <>
                          <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                          Creating Booking...
                        </>
                      ) : (
                        <>
                          Proceed to Payment
                          <ArrowRight className="ml-2 h-4 w-4" />
                        </>
                      )}
                    </Button>
                  </div>
                </form>
              </div>
            </div>
          </DialogContent>
        </Dialog>
      )}

      {/* Payment Modal - Shows after booking is created */}
      {showPayment && createdBookingId && session && (
        <PaymentModal
          bookingId={createdBookingId}
          amount={session.price}
          sessionName={`${session.subject} - Grade ${session.grade}`}
          open={showPayment}
          onSuccess={handlePaymentSuccess}
          onCancel={handlePaymentCancel}
        />
      )}
    </>
  )
}