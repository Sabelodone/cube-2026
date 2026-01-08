// app/api/page.tsx
"use client"

import { useEffect, useState } from "react"
import { getAvailableSessions, createBooking } from "../components/lib/api"
import { useToast } from "../hooks/use-toast"

export default function ApiTestPage() {
  const [status, setStatus] = useState<string>('Testing...')
  const [sessions, setSessions] = useState<any[]>([])
  const [bookingResult, setBookingResult] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [apiDetails, setApiDetails] = useState<any>({})
  const { toast } = useToast()
  
  useEffect(() => {
    testApiConnection()
    fetchBackendHealth()
  }, [])
  
  const testApiConnection = async () => {
    setStatus('Testing API connection...')
    setLoading(true)
    
    try {
      // Test fetching sessions
      const data = await getAvailableSessions()
      setSessions(data.slice(0, 3))
      setStatus(`✅ Connected! Found ${data.length} sessions`)
      toast({
        title: "Success",
        description: `Found ${data.length} sessions`,
      })
    } catch (error: any) {
      setStatus(`❌ Connection failed: ${error.message}`)
      console.error('Full error:', error)
      toast({
        title: "Connection Failed",
        description: error.message,
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }
  
  const fetchBackendHealth = async () => {
    try {
      const response = await fetch('http://localhost:8000/health', {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      })
      const health = await response.json()
      setApiDetails({
        backendHealth: health,
        timestamp: new Date().toISOString()
      })
    } catch (error) {
      console.error('Failed to fetch backend health:', error)
    }
  }
  
  const testBooking = async () => {
    if (sessions.length === 0) {
      toast({
        title: "No sessions",
        description: "No sessions available to book",
        variant: "destructive"
      })
      return
    }
    
    setLoading(true)
    try {
      const session = sessions[0]
      const bookingData = {
        session_id: session.id,
        student_name: "Test Student",
        student_email: "test@example.com",
        student_phone: "+27 11 222 3333",
        // REQUIRED FIELDS:
        grade: session.grade,
        subject: session.subject
      }
      
      console.log('Creating booking with data:', bookingData)
      const result = await createBooking(bookingData)
      setBookingResult(result)
      
      toast({
        title: "Booking Successful!",
        description: `Booking ID: ${result.id}. Amount: R${result.amount}`,
      })
      
      // Refresh sessions
      await testApiConnection()
    } catch (error: any) {
      console.error('Booking error details:', {
        error,
        response: error.response,
        data: error.response?.data,
        status: error.response?.status
      })
      
      toast({
        title: "Booking Failed",
        description: error.response?.data?.detail || error.message,
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }
  
  const testBookingWithGradeSubject = async () => {
    if (sessions.length === 0) {
      toast({
        title: "No sessions",
        description: "No sessions available to book",
        variant: "destructive"
      })
      return
    }
    
    setLoading(true)
    try {
      const session = sessions[0]
      const bookingData = {
        session_id: session.id,
        student_name: "Test Student",
        student_email: "test@example.com",
        student_phone: "+27 11 222 3333",
        // Use different grade/subject than session
        grade: 11,
        subject: "Physical Sciences"
      }
      
      console.log('Creating booking with grade/subject:', bookingData)
      const result = await createBooking(bookingData)
      setBookingResult(result)
      
      toast({
        title: "Booking Successful!",
        description: `Booking ID: ${result.id}. Amount: R${result.amount}`,
      })
      
      // Refresh sessions
      await testApiConnection()
    } catch (error: any) {
      console.error('Booking error details:', {
        error,
        response: error.response,
        data: error.response?.data,
        status: error.response?.status
      })
      
      toast({
        title: "Booking Failed",
        description: error.response?.data?.detail || error.message,
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }
  
  const clearLocalStorage = () => {
    localStorage.clear()
    sessionStorage.clear()
    toast({
      title: "Cleared",
      description: "Local storage cleared",
    })
  }
  
  const testSession = sessions[0]
  
  return (
    <div className="min-h-screen p-8 max-w-6xl mx-auto bg-gray-50">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">API Connection Test</h1>
        <p className="text-gray-600">Debug your tutoring booking API integration</p>
      </div>
      
      <div className="grid md:grid-cols-2 gap-6">
        {/* Left Column: Status & Actions */}
        <div className="space-y-6">
          {/* Connection Status */}
          <div className="bg-white p-6 border rounded-lg shadow-sm">
            <h2 className="font-bold text-lg mb-3 flex items-center gap-2">
              <span className={`w-3 h-3 rounded-full ${status.includes('✅') ? 'bg-green-500' : 'bg-red-500'}`}></span>
              Connection Status
            </h2>
            <p className={`mb-4 font-medium ${status.includes('✅') ? 'text-green-700' : 'text-red-700'}`}>
              {status}
            </p>
            <div className="flex flex-wrap gap-3">
              <button 
                onClick={testApiConnection}
                disabled={loading}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition"
              >
                {loading ? 'Testing...' : 'Test Connection'}
              </button>
              <button 
                onClick={clearLocalStorage}
                className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition"
              >
                Clear Storage
              </button>
              <button 
                onClick={() => window.location.reload()}
                className="px-4 py-2 bg-gray-200 text-gray-800 rounded-lg hover:bg-gray-300 transition"
              >
                Refresh Page
              </button>
            </div>
          </div>
          
          {/* API Details */}
          {apiDetails.backendHealth && (
            <div className="bg-white p-6 border rounded-lg shadow-sm">
              <h2 className="font-bold text-lg mb-3">Backend Health</h2>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-gray-600">Status:</span>
                  <span className={`font-semibold ${
                    apiDetails.backendHealth.status === 'healthy' ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {apiDetails.backendHealth.status}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Database:</span>
                  <span className={`font-semibold ${
                    apiDetails.backendHealth.database === 'connected' ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {apiDetails.backendHealth.database}
                  </span>
                </div>
                {apiDetails.backendHealth.payfast && (
                  <div className="flex justify-between">
                    <span className="text-gray-600">PayFast:</span>
                    <span className="font-semibold">{apiDetails.backendHealth.payfast}</span>
                  </div>
                )}
              </div>
            </div>
          )}
          
          {/* Test Booking */}
          {testSession && (
            <div className="bg-white p-6 border rounded-lg shadow-sm">
              <h2 className="font-bold text-lg mb-3">Test Booking</h2>
              <div className="mb-4 p-4 bg-blue-50 rounded-lg">
                <p className="font-semibold">{testSession.subject} (Grade {testSession.grade})</p>
                <p className="text-sm text-gray-600">
                  {testSession.session_type} • R{testSession.price}
                </p>
                <p className="text-sm text-gray-500">
                  Tutor: {testSession.tutor_name}
                </p>
                <div className="mt-2 text-xs text-gray-500">
                  <p>Session ID: {testSession.id}</p>
                  <p>Available: {testSession.is_available ? 'Yes' : 'No'}</p>
                  <p>Spots left: {testSession.spots_left}</p>
                </div>
              </div>
              
              <div className="space-y-3">
                <button 
                  onClick={testBooking}
                  disabled={loading || !testSession.is_available}
                  className={`w-full px-4 py-3 rounded-lg font-medium transition ${
                    testSession.is_available 
                      ? 'bg-green-600 hover:bg-green-700 text-white' 
                      : 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  } disabled:opacity-50`}
                >
                  {loading ? 'Processing...' : `Test Booking (Session Grade/Subject)`}
                </button>
                
                <button 
                  onClick={testBookingWithGradeSubject}
                  disabled={loading || !testSession.is_available}
                  className={`w-full px-4 py-3 rounded-lg font-medium transition ${
                    testSession.is_available 
                      ? 'bg-blue-600 hover:bg-blue-700 text-white' 
                      : 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  } disabled:opacity-50`}
                >
                  {loading ? 'Processing...' : `Test Booking (Custom Grade/Subject)`}
                </button>
              </div>
              
              {!testSession.is_available && (
                <p className="mt-2 text-sm text-red-600 text-center">
                  Session not available for booking
                </p>
              )}
            </div>
          )}
        </div>
        
        {/* Right Column: Results & Debug */}
        <div className="space-y-6">
          {/* Sample Sessions */}
          {sessions.length > 0 && (
            <div className="bg-white p-6 border rounded-lg shadow-sm">
              <div className="flex justify-between items-center mb-3">
                <h2 className="font-bold text-lg">Sample Sessions ({sessions.length})</h2>
                <span className="text-sm text-gray-500">First {sessions.length} results</span>
              </div>
              <div className="space-y-4">
                {sessions.map(session => (
                  <div key={session.id} className="p-4 border rounded-lg hover:border-blue-300 transition">
                    <div className="flex justify-between items-start mb-2">
                      <div>
                        <p className="font-semibold">{session.subject} (Grade {session.grade})</p>
                        <p className="text-sm text-gray-600 capitalize">{session.session_type} session</p>
                      </div>
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                        session.is_available ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                      }`}>
                        {session.is_available ? `${session.spots_left} spots` : 'Fully booked'}
                      </span>
                    </div>
                    
                    <div className="text-sm space-y-1">
                      <div className="flex justify-between">
                        <span className="text-gray-600">Tutor:</span>
                        <span>{session.tutor_name}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Time:</span>
                        <span>{new Date(session.start_time).toLocaleString()}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Price:</span>
                        <span className="font-medium">R{session.price}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Students:</span>
                        <span>{session.current_students}/{session.max_students}</span>
                      </div>
                    </div>
                    
                    <div className="mt-3 pt-3 border-t">
                      <details className="text-sm">
                        <summary className="cursor-pointer text-blue-600">Raw Data</summary>
                        <pre className="mt-2 p-2 bg-gray-50 rounded text-xs overflow-auto max-h-40">
                          {JSON.stringify(session, null, 2)}
                        </pre>
                      </details>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
          
          {/* Booking Result */}
          {bookingResult && (
            <div className="bg-white p-6 border rounded-lg shadow-sm">
              <div className="flex justify-between items-center mb-3">
                <h2 className="font-bold text-lg">Last Booking Result</h2>
                <span className="text-sm text-green-600 font-medium">✓ Success</span>
              </div>
              <div className="p-4 bg-green-50 rounded-lg mb-4">
                <p className="font-semibold">Booking ID: {bookingResult.id}</p>
                <p className="text-sm">Amount: R{bookingResult.amount}</p>
                <p className="text-sm">Status: {bookingResult.booking_status}</p>
                {bookingResult.grade && <p className="text-sm">Grade: {bookingResult.grade}</p>}
                {bookingResult.subject && <p className="text-sm">Subject: {bookingResult.subject}</p>}
                {bookingResult.student_grade && <p className="text-sm text-gray-500">Student Grade (API): {bookingResult.student_grade}</p>}
                {bookingResult.student_subject && <p className="text-sm text-gray-500">Student Subject (API): {bookingResult.student_subject}</p>}
              </div>
              
              <details className="text-sm">
                <summary className="cursor-pointer text-gray-600">Full Response</summary>
                <pre className="mt-2 p-3 bg-gray-50 rounded text-xs overflow-auto max-h-60">
                  {JSON.stringify(bookingResult, null, 2)}
                </pre>
              </details>
            </div>
          )}
          
          {/* Debug Information */}
          <div className="bg-white p-6 border rounded-lg shadow-sm">
            <h2 className="font-bold text-lg mb-3">Debug Information</h2>
            <div className="space-y-3 text-sm">
              <div className="p-3 bg-gray-50 rounded">
                <p className="font-medium mb-1">API Endpoints:</p>
                <ul className="list-disc pl-5 space-y-1 text-gray-600">
                  <li>Sessions: <code className="bg-gray-200 px-1 rounded">GET /api/v1/sessions/available</code></li>
                  <li>Booking: <code className="bg-gray-200 px-1 rounded">POST /api/v1/bookings/</code></li>
                  <li>Health: <code className="bg-gray-200 px-1 rounded">GET /health</code></li>
                </ul>
              </div>
              
              <div className="p-3 bg-gray-50 rounded">
                <p className="font-medium mb-1">Booking Data Structure (REQUIRED):</p>
                <div className="space-y-2">
                  <div>
                    <p className="font-medium text-xs">Required fields:</p>
                    <pre className="text-xs bg-gray-200 p-2 rounded">
{`{
  "session_id": 1,
  "student_name": "John Doe",
  "student_email": "john@example.com",
  "student_phone": "+27 11 222 3333",
  "grade": 12,      // REQUIRED
  "subject": "Mathematics"  // REQUIRED
}`}
                    </pre>
                  </div>
                </div>
              </div>
              
              <div className="p-3 bg-gray-50 rounded">
                <p className="font-medium mb-1">Troubleshooting Steps:</p>
                <ol className="list-decimal pl-5 space-y-1 text-gray-600">
                  <li>Open browser DevTools (F12)</li>
                  <li>Check Console for errors</li>
                  <li>Check Network tab for API requests</li>
                  <li>Verify backend is running on port 8000</li>
                  <li>Check CORS settings in backend</li>
                  <li>Test both booking methods above</li>
                </ol>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      {/* Footer */}
      <div className="mt-8 pt-6 border-t text-center text-sm text-gray-500">
        <p>Use this page to debug API connections between frontend (localhost:3000) and backend (localhost:8000)</p>
        <p className="mt-1">Check browser console for detailed error information</p>
      </div>
    </div>
  )
}