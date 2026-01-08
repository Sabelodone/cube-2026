// app/api/bookings/[id]/status/route.ts
import { NextRequest, NextResponse } from 'next/server'

export async function GET(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  try {
    const bookingId = params.id
    
    // Call your backend API
    const backendUrl = process.env.BACKEND_URL || 'http://localhost:8000'
    const response = await fetch(
      `${backendUrl}/api/v1/payments/${bookingId}/status`,
      {
        headers: {
          'Accept': 'application/json',
        },
        cache: 'no-store' // Don't cache payment status
      }
    )

    if (!response.ok) {
      throw new Error(`Backend error: ${response.status}`)
    }

    const data = await response.json()
    return NextResponse.json(data)
    
  } catch (error) {
    console.error('Booking status fetch error:', error)
    return NextResponse.json(
      { 
        error: 'Failed to fetch booking status',
        details: error instanceof Error ? error.message : 'Unknown error'
      },
      { status: 500 }
    )
  }
}