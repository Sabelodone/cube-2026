"use client"

import { useState, useEffect, useCallback, useMemo } from "react"
import { TutoringNav } from "../components/tutoring-nav"
import { Calendar } from "../components/ui/calendar"
import { Button } from "../components/ui/button"
import { Badge } from "../components/ui/badge"
import { Card, CardContent } from "../components/ui/card"
import { CheckCircle2, Clock, Users, GraduationCap, Star, Loader2, BookOpen, FilterX, Zap, Calendar as CalendarIcon, User } from "lucide-react"
import { cn } from "@/app/components/lib/utils"
import { format, isToday, isTomorrow, isSunday, isSaturday, parseISO } from "date-fns"
import { useToast } from "../hooks/use-toast"
import { getAvailableSessions, createBooking, getSessionFilters } from "../components/lib/api"
import { BookingModal } from "../components/booking-modal"

interface Session {
  id: number
  subject: string
  grade: number
  start_time: string
  tutor_name: string
  tutor_rating?: number
  session_type: "group" | "private"
  max_students: number
  current_students: number
  price: number
  spots_left: number
  is_available: boolean
  duration_minutes?: number
}

interface FilterOptions {
  subjects: string[]
  grades: number[]
  session_types: ("group" | "private")[]
}

// YOUR EXACT REQUIREMENTS
const YOUR_REQUIREMENTS = {
  subjects: ["Mathematics", "Physical Sciences"],
  grades: [10, 11, 12],
  tutor: "Amanda Motaung",
  groupSessions: {
    day: "Sunday",
    times: ["10:00", "14:00"],
    price: 500,
    maxStudents: 15
  },
  privateSessions: {
    days: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
    times: ["16:00", "17:00", "18:00"],
    price: 200,
    maxStudents: 1
  }
}

// Helper function to get time-based greeting
const getTimeGreeting = () => {
  const hour = new Date().getHours()
  if (hour < 12) return "Good morning"
  if (hour < 17) return "Good afternoon"
  return "Good evening"
}

export default function BookingPage() {
  const [selectedDate, setSelectedDate] = useState<Date | undefined>(undefined) // No default date
  const [selectedType, setSelectedType] = useState<"group" | "private" | "all">("all")
  const [selectedSubject, setSelectedSubject] = useState<string>("all")
  const [selectedGrade, setSelectedGrade] = useState<number | "all">("all")
  const [sessions, setSessions] = useState<Session[]>([])
  const [loading, setLoading] = useState(false)
  const [bookingLoading, setBookingLoading] = useState<number | null>(null)
  const [showBookingModal, setShowBookingModal] = useState(false)
  const [selectedSession, setSelectedSession] = useState<Session | null>(null)
  const { toast } = useToast()

  // Add debugging
  useEffect(() => {
    console.log("🔄 Sessions state updated:", sessions.length)
    console.log("🔄 Selected filters:", {
      date: selectedDate,
      subject: selectedSubject,
      grade: selectedGrade,
      type: selectedType
    })
  }, [sessions, selectedDate, selectedSubject, selectedGrade, selectedType])

  // Fetch sessions whenever filters change
  useEffect(() => {
    console.log("🔄 Filters changed, fetching sessions...")
    fetchSessions()
  }, [selectedDate, selectedType, selectedSubject, selectedGrade])

  const fetchSessions = useCallback(async () => {
    setLoading(true)
    try {
      const params: any = {}
      
      // Only add date filter if a date is selected
      if (selectedDate) {
        params.date = format(selectedDate, 'yyyy-MM-dd')
      }
      
      // Add other filters only if not "all"
      if (selectedType !== 'all') params.session_type = selectedType
      if (selectedSubject !== 'all') params.subject = selectedSubject
      if (selectedGrade !== 'all') params.grade = selectedGrade
      
      console.log("📡 Fetching sessions with params:", params)
      
      const data = await getAvailableSessions(params)
      console.log("📦 Raw API response:", data)
      
      // Transform sessions - FIXED: Ensure proper typing
      const transformedSessions: Session[] = data.map((session: any) => {
        // Parse date properly
        const startTime = new Date(session.start_time)
        
        return {
          id: Number(session.id) || 0,
          subject: session.subject || "Unknown",
          grade: Number(session.grade) || 10,
          start_time: session.start_time,
          tutor_name: session.tutor_name || YOUR_REQUIREMENTS.tutor,
          tutor_rating: session.tutor_rating || 4.5,
          session_type: session.session_type || "group",
          max_students: Number(session.max_students) || 1,
          current_students: Number(session.current_students) || 0,
          price: Number(session.price) || 0,
          spots_left: Number(session.spots_left) || (session.max_students - session.current_students),
          is_available: session.is_available !== false,
          duration_minutes: session.duration_minutes || 60
        }
      })
      
      console.log("🔄 Transformed sessions:", transformedSessions)
      setSessions(transformedSessions)
      
    } catch (error: any) {
      console.error("❌ Error fetching sessions:", error)
      toast({
        title: "Error",
        description: error.response?.data?.detail || "Failed to load sessions",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }, [selectedDate, selectedType, selectedSubject, selectedGrade, toast])

  const handleBookingClick = useCallback((session: Session) => {
    console.log("🔘 Book Now clicked for session:", session)
    
    // Validate session
    if (!session.id || session.id <= 0) {
      console.error("❌ Invalid session ID:", session.id)
      toast({
        title: "Error",
        description: "Invalid session. Please try again.",
        variant: "destructive"
      })
      return
    }
    
    // Set both states
    setSelectedSession(session)
    setShowBookingModal(true)
    
    console.log("✅ Modal should open now")
  }, [toast])

  const handleBookingSubmit = useCallback(async (bookingData: {
    student_name: string;
    student_email: string;
    student_phone?: string;
  }) => {
    if (!selectedSession) return { success: false, message: "No session selected" }
    
    console.log("📤 Submitting booking for session:", selectedSession)
    
    setBookingLoading(selectedSession.id)
    try {
      const bookingResponse = await createBooking({
        session_id: selectedSession.id,
        student_name: bookingData.student_name,
        student_email: bookingData.student_email,
        student_phone: bookingData.student_phone || undefined,
      })
      
      console.log("✅ Booking created:", bookingResponse)
      
      toast({
        title: "Booking Created!",
        description: "Your booking has been created. Proceeding to payment...",
      })
      
      return { success: true, bookingId: bookingResponse.id }
    } catch (error: any) {
      console.error("❌ Booking error:", error)
      
      let errorMessage = error.response?.data?.detail || "Unable to book session"
      if (Array.isArray(errorMessage)) {
        errorMessage = errorMessage.map(err => err.msg).join(', ')
      }
      
      toast({
        title: "Booking Failed",
        description: errorMessage,
        variant: "destructive"
      })
      return { success: false, message: errorMessage }
    } finally {
      setBookingLoading(null)
    }
  }, [selectedSession, toast])

  const handleCloseBookingModal = useCallback(() => {
    console.log("🔘 Closing booking modal")
    setShowBookingModal(false)
    setSelectedSession(null)
  }, [])

  const handleClearFilters = useCallback(() => {
    setSelectedType("all")
    setSelectedSubject("all")
    setSelectedGrade("all")
    setSelectedDate(undefined) // Clear date
    console.log("🗑️ All filters cleared")
  }, [])

  // Format functions
  const formatTime = useCallback((dateString: string) => {
    try {
      return format(parseISO(dateString), 'h:mm a')
    } catch {
      return "Invalid time"
    }
  }, [])

  const formatDate = useCallback((dateString: string) => {
    try {
      const date = parseISO(dateString)
      if (isToday(date)) return "Today"
      if (isTomorrow(date)) return "Tomorrow"
      return format(date, 'EEE, MMM d')
    } catch {
      return "Invalid date"
    }
  }, [])

  const formatDay = useCallback((dateString: string) => {
    try {
      const date = parseISO(dateString)
      return format(date, 'EEEE') // Monday, Tuesday, etc.
    } catch {
      return "Invalid day"
    }
  }, [])

  // Check if date is Sunday (for group sessions)
  const isDateSunday = useCallback((date: Date) => {
    return isSunday(date)
  }, [])

  // Filter sessions based on selections
  const filteredSessions = useMemo(() => {
    return sessions.filter(session => {
      // Filter by session type
      if (selectedType !== 'all' && session.session_type !== selectedType) return false
      
      // Filter by subject
      if (selectedSubject !== 'all' && session.subject !== selectedSubject) return false
      
      // Filter by grade
      if (selectedGrade !== 'all' && session.grade !== selectedGrade) return false
      
      return true
    })
  }, [sessions, selectedType, selectedSubject, selectedGrade])

  // Calculate statistics
  const sessionStats = useMemo(() => {
    const totalSessions = filteredSessions.length
    const groupSessions = filteredSessions.filter(s => s.session_type === 'group').length
    const privateSessions = totalSessions - groupSessions
    const upcomingToday = filteredSessions.filter(s => {
      const sessionDate = parseISO(s.start_time)
      return isToday(sessionDate)
    }).length

    return { totalSessions, groupSessions, privateSessions, upcomingToday }
  }, [filteredSessions])

  const isFilterActive = selectedType !== 'all' || selectedSubject !== 'all' || selectedGrade !== 'all' || selectedDate !== undefined

  return (
    <>
      <div className="min-h-screen bg-gradient-to-b from-white to-slate-50">
        <TutoringNav />

        {/* Hero Section */}
        <section className="py-12 border-b bg-gradient-to-r from-primary/5 via-white to-primary/5">
          <div className="container mx-auto px-4 max-w-6xl">
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-3">
                  <div className="h-2 w-12 bg-primary rounded-full"></div>
                  <span className="text-sm font-medium text-primary">BOOK TUTORING WITH AMANDA MOTAUNG</span>
                </div>
                <h1 className="text-4xl md:text-5xl font-bold mb-3 bg-gradient-to-r from-slate-900 to-slate-700 bg-clip-text text-transparent">
                  {getTimeGreeting()}, Book Your Session
                </h1>
                <p className="text-lg text-slate-600 max-w-2xl">
                  Choose between Mathematics or Physical Sciences for Grades 10-12. 
                  Group classes on Sundays, 1-on-1 sessions on weekdays.
                </p>
                
                {/* Session Type Quick Selector */}
                <div className="flex flex-wrap gap-2 mt-6">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setSelectedType("all")}
                    className={cn(
                      "rounded-full",
                      selectedType === "all" && "bg-primary text-white"
                    )}
                  >
                    All Sessions
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setSelectedType("group")}
                    className={cn(
                      "rounded-full",
                      selectedType === "group" && "bg-primary text-white"
                    )}
                  >
                    <Users className="w-4 h-4 mr-2" />
                    Sunday Group Classes
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setSelectedType("private")}
                    className={cn(
                      "rounded-full",
                      selectedType === "private" && "bg-primary text-white"
                    )}
                  >
                    <User className="w-4 h-4 mr-2" />
                    Weekday 1-on-1
                  </Button>
                  {isFilterActive && (
                    <Button
                      variant="outline"
                      onClick={handleClearFilters}
                      className="rounded-full text-red-600 border-red-200 hover:bg-red-50 hover:border-red-300"
                    >
                      <FilterX className="w-4 h-4 mr-2" />
                      Clear All
                    </Button>
                  )}
                </div>
              </div>
              
              {/* Stats Display */}
              <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
                <p className="text-sm text-slate-600 mb-2">Quick Stats</p>
                <div className="flex items-center gap-4">
                  <div className="text-center">
                    <p className="text-2xl font-bold text-primary">{sessionStats.totalSessions}</p>
                    <p className="text-xs text-slate-500">Available</p>
                  </div>
                  <div className="text-center">
                    <p className="text-2xl font-bold text-green-600">{sessionStats.groupSessions}</p>
                    <p className="text-xs text-slate-500">Group</p>
                  </div>
                  <div className="text-center">
                    <p className="text-2xl font-bold text-blue-600">{sessionStats.privateSessions}</p>
                    <p className="text-xs text-slate-500">Private</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Main Content */}
        <section className="py-8">
          <div className="container mx-auto px-4 max-w-7xl">
            <div className="grid lg:grid-cols-12 gap-8">
              {/* Left: Filters Panel */}
              <div className="lg:col-span-4 space-y-6">
                <Card className="border-slate-200 shadow-lg">
                  <CardContent className="p-6 space-y-6">
                    {/* Tutor Info */}
                    <div className="p-4 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl border border-blue-200">
                      <div className="flex items-center gap-3 mb-3">
                        <div className="w-12 h-12 rounded-full bg-gradient-to-r from-primary to-primary/80 flex items-center justify-center">
                          <span className="text-white font-bold text-lg">AM</span>
                        </div>
                        <div>
                          <h3 className="font-bold text-lg">Amanda Motaung</h3>
                          <p className="text-sm text-slate-600">Your Tutor</p>
                        </div>
                      </div>
                      <div className="flex items-center gap-2 text-sm text-slate-600">
                        <Star className="w-4 h-4 fill-yellow-400 text-yellow-400" />
                        <span className="font-semibold">4.8</span>
                        <span>(120+ reviews)</span>
                      </div>
                    </div>

                    {/* Subject Filter */}
                    <div>
                      <h3 className="font-bold flex items-center gap-2 mb-4 text-lg">
                        <BookOpen className="w-5 h-5 text-primary" />
                        Choose Subject
                      </h3>
                      <div className="space-y-3">
                        <button
                          onClick={() => setSelectedSubject("all")}
                          className={cn(
                            "w-full p-4 rounded-xl border text-left transition-all duration-200 flex items-center justify-between",
                            selectedSubject === "all"
                              ? "border-primary bg-primary/5 shadow-sm"
                              : "border-slate-200 hover:border-slate-300 hover:bg-slate-50"
                          )}
                        >
                          <div>
                            <p className="font-semibold">Both Subjects</p>
                            <p className="text-sm text-slate-500">Mathematics & Physical Sciences</p>
                          </div>
                          {selectedSubject === "all" && (
                            <CheckCircle2 className="w-5 h-5 text-primary" />
                          )}
                        </button>
                        
                        {YOUR_REQUIREMENTS.subjects.map((subject) => (
                          <button
                            key={subject}
                            onClick={() => setSelectedSubject(subject)}
                            className={cn(
                              "w-full p-4 rounded-xl border text-left transition-all duration-200 flex items-center justify-between",
                              selectedSubject === subject
                                ? "border-primary bg-primary/5 shadow-sm"
                                : "border-slate-200 hover:border-slate-300 hover:bg-slate-50"
                            )}
                          >
                            <div>
                              <p className="font-semibold">{subject}</p>
                              <p className="text-sm text-slate-500">
                                Grade 10-12 • {subject === "Mathematics" ? "Algebra, Calculus" : "Physics, Chemistry"}
                              </p>
                            </div>
                            {selectedSubject === subject && (
                              <CheckCircle2 className="w-5 h-5 text-primary" />
                            )}
                          </button>
                        ))}
                      </div>
                    </div>

                    {/* Grade Filter */}
                    <div>
                      <h3 className="font-bold flex items-center gap-2 mb-4 text-lg">
                        <GraduationCap className="w-5 h-5 text-primary" />
                        Select Grade
                      </h3>
                      <div className="grid grid-cols-3 gap-3">
                        <button
                          onClick={() => setSelectedGrade("all")}
                          className={cn(
                            "p-4 rounded-xl border transition-all duration-200 flex flex-col items-center",
                            selectedGrade === "all"
                              ? "border-primary bg-primary/5 shadow-sm"
                              : "border-slate-200 hover:border-slate-300 hover:bg-slate-50"
                          )}
                        >
                          <span className="font-bold text-lg">All</span>
                          <span className="text-xs text-slate-500 mt-1">Grades</span>
                        </button>
                        
                        {YOUR_REQUIREMENTS.grades.map((grade) => (
                          <button
                            key={grade}
                            onClick={() => setSelectedGrade(grade)}
                            className={cn(
                              "p-4 rounded-xl border transition-all duration-200 flex flex-col items-center",
                              selectedGrade === grade
                                ? "border-primary bg-primary/5 shadow-sm"
                                : "border-slate-200 hover:border-slate-300 hover:bg-slate-50"
                            )}
                          >
                            <span className="font-bold text-lg">{grade}</span>
                            <span className="text-xs text-slate-500 mt-1">
                              {grade === 10 ? "Foundation" : grade === 11 ? "Intermediate" : "Advanced"}
                            </span>
                          </button>
                        ))}
                      </div>
                    </div>

                    {/* Date Selector */}
                    <div>
                      <h3 className="font-bold flex items-center gap-2 mb-4 text-lg">
                        <CalendarIcon className="w-5 h-5 text-primary" />
                        {selectedDate ? "Selected Date" : "Choose Date (Optional)"}
                      </h3>
                      <div className="mb-4">
                        <Calendar
                          mode="single"
                          selected={selectedDate}
                          onSelect={setSelectedDate}
                          className="rounded-xl border border-slate-200 p-3"
                        />
                      </div>
                      <div className="flex gap-2">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => setSelectedDate(undefined)}
                          className="flex-1"
                        >
                          Clear Date
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => {
                            const nextSunday = new Date()
                            while (!isSunday(nextSunday)) {
                              nextSunday.setDate(nextSunday.getDate() + 1)
                            }
                            setSelectedDate(nextSunday)
                            setSelectedType("group")
                          }}
                          className="flex-1"
                        >
                          Next Sunday
                        </Button>
                      </div>
                    </div>

                    {/* Session Info */}
                    <div className="pt-6 border-t border-slate-200">
                      <h3 className="font-bold mb-3 text-lg">Session Types</h3>
                      <div className="space-y-3">
                        <div className="p-3 bg-green-50 rounded-lg border border-green-200">
                          <div className="flex items-center gap-2 mb-1">
                            <Users className="w-4 h-4 text-green-600" />
                            <p className="font-semibold text-green-800">Sunday Group Classes</p>
                          </div>
                          <p className="text-sm text-green-700">R500 • 15 students max • 60 minutes</p>
                          <p className="text-xs text-green-600 mt-1">Times: 10:00 AM & 2:00 PM</p>
                        </div>
                        <div className="p-3 bg-blue-50 rounded-lg border border-blue-200">
                          <div className="flex items-center gap-2 mb-1">
                            <User className="w-4 h-4 text-blue-600" />
                            <p className="font-semibold text-blue-800">Weekday 1-on-1</p>
                          </div>
                          <p className="text-sm text-blue-700">R200 • Personal attention • 60 minutes</p>
                          <p className="text-xs text-blue-600 mt-1">Mon-Fri: 4:00, 5:00, 6:00 PM</p>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* Right: Sessions List */}
              <div className="lg:col-span-8">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
                  <div>
                    <h2 className="text-3xl font-bold bg-gradient-to-r from-slate-900 to-slate-700 bg-clip-text text-transparent">
                      Available Sessions
                    </h2>
                    <div className="flex items-center gap-2 mt-2">
                      {selectedDate ? (
                        <p className="text-slate-600">
                          {format(selectedDate, 'EEEE, MMMM d, yyyy')}
                        </p>
                      ) : (
                        <p className="text-slate-600">All upcoming dates</p>
                      )}
                      {selectedSubject !== 'all' && (
                        <Badge variant="secondary" className="bg-blue-100 text-blue-800">
                          {selectedSubject}
                        </Badge>
                      )}
                      {selectedGrade !== 'all' && (
                        <Badge variant="secondary" className="bg-green-100 text-green-800">
                          Grade {selectedGrade}
                        </Badge>
                      )}
                      {selectedType !== 'all' && (
                        <Badge variant="secondary" className="bg-purple-100 text-purple-800">
                          {selectedType === 'group' ? 'Sunday Group' : 'Weekday Private'}
                        </Badge>
                      )}
                    </div>
                  </div>
                  
                  <div className="flex items-center gap-3">
                    {loading && (
                      <div className="flex items-center gap-2 text-slate-600">
                        <Loader2 className="w-4 h-4 animate-spin" />
                        <span className="text-sm">Loading sessions...</span>
                      </div>
                    )}
                    <span className="text-sm font-medium text-slate-700">
                      {filteredSessions.length} session{filteredSessions.length !== 1 ? 's' : ''} found
                    </span>
                  </div>
                </div>

                {loading ? (
                  <div className="space-y-4">
                    {[...Array(3)].map((_, i) => (
                      <Card key={i} className="animate-pulse border-slate-200">
                        <CardContent className="p-6">
                          <div className="h-5 bg-slate-200 rounded w-3/4 mb-4"></div>
                          <div className="h-3 bg-slate-200 rounded w-1/2"></div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                ) : filteredSessions.length === 0 ? (
                  <Card className="border-dashed border-2 border-slate-300 bg-gradient-to-b from-white to-slate-50">
                    <CardContent className="p-12 text-center">
                      <div className="w-20 h-20 mx-auto mb-6 rounded-full bg-gradient-to-br from-slate-100 to-slate-200 flex items-center justify-center">
                        <Clock className="w-10 h-10 text-slate-400" />
                      </div>
                      <h3 className="font-bold text-2xl mb-3 text-slate-700">No sessions available</h3>
                      <p className="text-slate-600 mb-6 max-w-md mx-auto">
                        {selectedDate 
                          ? `No ${selectedSubject !== 'all' ? selectedSubject + ' ' : ''}`
                            + `${selectedGrade !== 'all' ? `Grade ${selectedGrade} ` : ''}`
                            + `${selectedType !== 'all' ? selectedType : ''} sessions found for ${format(selectedDate, 'MMMM d')}.`
                          : `Try selecting different filters or choose a specific date.`
                        }
                      </p>
                      <div className="flex flex-col sm:flex-row gap-3 justify-center">
                        <Button onClick={handleClearFilters} variant="default" className="rounded-full">
                          <FilterX className="w-4 h-4 mr-2" />
                          Clear All Filters
                        </Button>
                        <Button 
                          onClick={() => {
                            const nextSunday = new Date()
                            while (!isSunday(nextSunday)) {
                              nextSunday.setDate(nextSunday.getDate() + 1)
                            }
                            setSelectedDate(nextSunday)
                            setSelectedType("group")
                          }}
                          variant="outline" 
                          className="rounded-full"
                        >
                          <Zap className="w-4 h-4 mr-2" />
                          Show Next Sunday Group Classes
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ) : (
                  <div className="space-y-4">
                    {filteredSessions.map((session) => {
                      const sessionDate = parseISO(session.start_time)
                      const isSessionToday = isToday(sessionDate)
                      const isSessionSunday = isSunday(sessionDate)
                      
                      return (
                        <Card
                          key={session.id}
                          className={cn(
                            "border-slate-200 shadow-sm hover:shadow-lg transition-all duration-300 overflow-hidden",
                            !session.is_available && "opacity-70",
                            isSessionToday && "border-l-4 border-l-primary"
                          )}
                        >
                          <CardContent className="p-6">
                            <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
                              <div className="space-y-4 flex-1">
                                <div className="flex items-start justify-between">
                                  <div className="space-y-3">
                                    <div className="flex items-center gap-3 flex-wrap">
                                      <Badge 
                                        variant="outline" 
                                        className={cn(
                                          "rounded-full border-2 font-semibold",
                                          session.grade === 10 ? "border-blue-500 text-blue-700" :
                                          session.grade === 11 ? "border-green-500 text-green-700" :
                                          "border-purple-500 text-purple-700"
                                        )}
                                      >
                                        Grade {session.grade}
                                      </Badge>
                                      <h4 className="text-xl font-bold text-slate-900">{session.subject}</h4>
                                      {session.session_type === 'private' ? (
                                        <Badge className="bg-blue-100 text-blue-800 hover:bg-blue-100 border border-blue-200">
                                          1-on-1 Private
                                        </Badge>
                                      ) : (
                                        <Badge className="bg-green-100 text-green-800 hover:bg-green-100 border border-green-200">
                                          Sunday Group Class
                                        </Badge>
                                      )}
                                      {isSessionToday && (
                                        <Badge className="bg-red-100 text-red-800 hover:bg-red-100">
                                          Today
                                        </Badge>
                                      )}
                                      {isSessionSunday && session.session_type === 'group' && (
                                        <Badge className="bg-yellow-100 text-yellow-800 hover:bg-yellow-100">
                                          Sunday
                                        </Badge>
                                      )}
                                    </div>
                                    
                                    <div className="flex flex-wrap items-center gap-4 text-sm text-slate-600">
                                      <div className="flex items-center gap-2">
                                        <CalendarIcon className="w-4 h-4" />
                                        {formatDay(session.start_time)}, {formatDate(session.start_time)} • {formatTime(session.start_time)}
                                      </div>
                                      <div className="flex items-center gap-2">
                                        <Clock className="w-4 h-4" />
                                        <span>{session.duration_minutes || 60} minutes</span>
                                      </div>
                                      <div className="flex items-center gap-2">
                                        <User className="w-4 h-4" />
                                        <span className="font-medium">{session.tutor_name}</span>
                                        {session.tutor_rating && session.tutor_rating > 0 && (
                                          <div className="flex items-center gap-1">
                                            <Star className="w-3 h-3 fill-yellow-400 text-yellow-400" />
                                            <span className="text-xs font-semibold">{session.tutor_rating.toFixed(1)}</span>
                                          </div>
                                        )}
                                      </div>
                                    </div>
                                  </div>
                                  
                                  <div className="lg:hidden text-right">
                                    <p className="text-2xl font-bold text-slate-900">R{session.price.toFixed(2)}</p>
                                    <p className="text-xs text-slate-500">
                                      {session.session_type === 'group' ? 'per session' : 'per hour'}
                                    </p>
                                  </div>
                                </div>
                                
                                {session.session_type === 'group' && (
                                  <div className="w-full max-w-md">
                                    <div className="flex justify-between text-sm mb-2">
                                      <span className="text-slate-700">Available spots</span>
                                      <span className="font-medium">
                                        {session.spots_left} of {session.max_students} left
                                      </span>
                                    </div>
                                    <div className="h-2 bg-slate-200 rounded-full overflow-hidden">
                                      <div 
                                        className={cn(
                                          "h-full rounded-full transition-all duration-500",
                                          session.spots_left > session.max_students / 2 
                                            ? "bg-green-500" 
                                            : session.spots_left > session.max_students / 4
                                            ? "bg-yellow-500"
                                            : "bg-red-500"
                                        )}
                                        style={{ 
                                          width: `${(session.current_students / session.max_students) * 100}%` 
                                        }}
                                      />
                                    </div>
                                  </div>
                                )}
                              </div>

                              <div className="flex flex-col items-end gap-4 min-w-[180px]">
                                <div className="hidden lg:block text-right">
                                  <p className="text-3xl font-bold text-slate-900">R{session.price.toFixed(2)}</p>
                                  <p className="text-sm text-slate-500">
                                    {session.session_type === 'group' ? 'per session' : 'per hour'}
                                  </p>
                                </div>
                                
                                <div className="text-right">
                                  <p className={cn(
                                    "text-sm font-bold uppercase tracking-wider",
                                    session.is_available 
                                      ? session.spots_left > 3 
                                        ? "text-green-600" 
                                        : "text-amber-600"
                                      : "text-red-500"
                                  )}>
                                    {session.is_available 
                                      ? session.spots_left > 3 
                                        ? `${session.spots_left} spots available` 
                                        : `Only ${session.spots_left} spot${session.spots_left !== 1 ? 's' : ''} left!`
                                      : "Fully booked"
                                    }
                                  </p>
                                </div>
                                
                                <Button
                                  disabled={!session.is_available || bookingLoading === session.id}
                                  onClick={() => handleBookingClick(session)}
                                  className={cn(
                                    "rounded-full h-12 px-8 min-w-[140px] font-semibold",
                                    bookingLoading === session.id && "opacity-50",
                                    !session.is_available 
                                      ? "bg-slate-300 text-slate-700" 
                                      : "bg-gradient-to-r from-primary to-primary/90 hover:from-primary/90 hover:to-primary"
                                  )}
                                >
                                  {bookingLoading === session.id ? (
                                    <>
                                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                                      Processing...
                                    </>
                                  ) : !session.is_available ? (
                                    "Fully Booked"
                                  ) : (
                                    <>
                                      <CheckCircle2 className="w-4 h-4 mr-2" />
                                      Book Now
                                    </>
                                  )}
                                </Button>
                              </div>
                            </div>
                          </CardContent>
                        </Card>
                      )
                    })}
                  </div>
                )}
              </div>
            </div>
          </div>
        </section>
      </div>

      {/* Debug Info (remove in production) */}
      {process.env.NODE_ENV === 'development' && (
        <div className="fixed bottom-4 left-4 bg-black/80 text-white text-xs p-2 rounded z-50">
          <div>Total Sessions: {sessions.length}</div>
          <div>Filtered: {filteredSessions.length}</div>
          <div>Loading: {loading ? 'Yes' : 'No'}</div>
          <div>Modal: {showBookingModal ? 'Open' : 'Closed'}</div>
        </div>
      )}

      {/* Booking Modal */}
      <BookingModal
        session={selectedSession}
        loading={bookingLoading === selectedSession?.id}
        onSubmit={handleBookingSubmit}
        onClose={handleCloseBookingModal}
        showModal={showBookingModal}
      />
    </>
  )
}