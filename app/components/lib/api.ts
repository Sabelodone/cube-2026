// components/lib/api.ts
import axios from 'axios';

// Use relative path - Next.js will proxy to backend
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || '/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add request interceptor for debugging
api.interceptors.request.use(
  (config) => {
    console.log(`[API Request] ${config.method?.toUpperCase()} ${config.baseURL}${config.url}`);
    if (config.params) console.log('  Params:', config.params);
    if (config.data) console.log('  Data:', config.data);
    return config;
  },
  (error) => {
    console.error('[API Request Error]', error);
    return Promise.reject(error);
  }
);

// Add response interceptor for debugging
api.interceptors.response.use(
  (response) => {
    console.log(`[API Response] ${response.status} ${response.config.url}`);
    console.log('Response data:', response.data);
    return response;
  },
  (error) => {
    console.error('[API Response Error]', error.response?.status, error.config?.url);
    console.error('Error details:', error.response?.data);
    return Promise.reject(error);
  }
);

// Define interfaces
export interface BookingResponse {
  id: number; 
  session_id: number;
  student_name: string;
  student_email: string;
  student_phone?: string;
  student_grade?: number;
  student_subject?: string;
  grade?: number;
  subject?: string;
  amount: number;
  currency: string;
  booking_status: string;
  payment_status: string;
  payment_reference?: string;
  created_at: string;
  updated_at?: string;
  paid_at?: string;
}

export interface FilterOptions {
  subjects: string[];
  grades: number[];
  session_types: ("group" | "private")[];
}

// Sessions API - FIXED VERSION
export const getAvailableSessions = async (params?: any) => {
  try {
    console.log('📡 Fetching sessions with params:', params);
    const response = await api.get('/sessions/available', { params });
    console.log(`📊 Found ${response.data.length} sessions`);
    
    // If no sessions found, log detailed info for debugging
    if (response.data.length === 0) {
      console.warn('⚠️ No sessions found in database. Please check:');
      console.warn('  1. Database has session records');
      console.warn('  2. Sessions are active (is_active = true)');
      console.warn('  3. Session start_time is in the future');
      console.warn('  4. Session has available spots (current_students < max_students)');
      
      // Try to fetch without filters to see if any sessions exist
      try {
        console.log('🔄 Trying to fetch all sessions without filters...');
        const allSessions = await api.get('/sessions/available');
        console.log(`🔄 Total sessions in database: ${allSessions.data.length}`);
        
        if (allSessions.data.length > 0) {
          console.log('✅ Sessions exist but don\'t match your filters:', allSessions.data);
        }
      } catch (innerError) {
        console.error('❌ Error fetching all sessions:', innerError);
      }
    }
    
    return response.data;
  } catch (error: any) {
    console.error('❌ Error fetching sessions:', error);
    
    // Don't throw error, return empty array to prevent UI crash
    return [];
  }
};

// Get session filter options
export const getSessionFilters = async (): Promise<FilterOptions> => {
  try {
    console.log('Fetching session filters');
    const response = await api.get('/sessions/filters');
    console.log('Filters received:', response.data);
    
    // Validate and sanitize the response
    const data = response.data;
    
    // Ensure subjects is an array
    let subjects: string[] = [];
    if (Array.isArray(data.subjects)) {
      subjects = data.subjects.filter((subject: any) => 
        subject && typeof subject === 'string'
      ).map((subject: string) => subject.trim());
    }
    
    if (subjects.length === 0) {
      subjects = ["Mathematics", "Physical Sciences"];
    }
    
    // Ensure grades is an array of numbers
    let grades: number[] = [];
    if (Array.isArray(data.grades)) {
      grades = data.grades.filter((grade: any) => 
        grade && !isNaN(Number(grade))
      ).map((grade: any) => Number(grade));
      
      // Remove duplicates and sort
      grades = [...new Set(grades)].sort((a, b) => a - b);
    }
    
    if (grades.length === 0) {
      grades = [10, 11, 12];
    }
    
    // Ensure session_types is an array
    let session_types: ("group" | "private")[] = [];
    if (Array.isArray(data.session_types)) {
      const validTypes = data.session_types.filter((type: any) => 
        type && (type === "group" || type === "private")
      );
      session_types = validTypes.length > 0 ? validTypes : ["group", "private"];
    } else {
      session_types = ["group", "private"];
    }
    
    return {
      subjects,
      grades,
      session_types
    };
  } catch (error: any) {
    console.error('Error fetching filters:', error);
    // Return default filters on error
    return {
      subjects: ["Mathematics", "Physical Sciences"],
      grades: [10, 11, 12],
      session_types: ["group", "private"]
    };
  }
};

// FIXED createBooking function
export const createBooking = async (bookingData: { 
  session_id: number;
  student_name: string;
  student_email: string;
  student_phone?: string;
}): Promise<BookingResponse> => {
  try {
    console.log('Creating booking with data:', bookingData);
    
    const payload: any = {
      session_id: bookingData.session_id,
      student_name: bookingData.student_name,
      student_email: bookingData.student_email,
    };
    
    if (bookingData.student_phone && bookingData.student_phone.trim()) {
      payload.student_phone = bookingData.student_phone.trim();
    } else {
      payload.student_phone = null;
    }
    
    console.log('Sending payload to API:', payload);
    
    const response = await api.post('/bookings/', payload);
    
    console.log('✅ Booking created successfully:', response.data);
    return response.data;
  } catch (error: any) {
    console.error('❌ Error creating booking:');
    console.error('Status:', error.response?.status);
    console.error('Data:', error.response?.data);
    
    const errorMessage = error.response?.data?.detail || 
                       error.response?.data?.message || 
                       error.message || 
                       'Unknown error creating booking';
    
    const detailedError = new Error(`Booking failed: ${errorMessage}`);
    (detailedError as any).response = error.response;
    throw detailedError;
  }
};

// Payment API
export const initiatePayment = async (paymentData: {
  booking_id: number;
  return_url: string;
  cancel_url: string;
}): Promise<{
  payment_url: string;
  payment_id: string;
  booking_id: number;
}> => {
  try {
    console.log('Initiating payment:', paymentData);
    const response = await api.post(`/bookings/${paymentData.booking_id}/payment`, {
      return_url: paymentData.return_url,
      cancel_url: paymentData.cancel_url
    });
    console.log('Payment initiated:', response.data);
    return response.data;
  } catch (error: any) {
    console.error('Error initiating payment:', error);
    throw error;
  }
};

// Get booking status
export const getBookingStatus = async (bookingId: number): Promise<{
  booking_id: number;
  booking_status: string;
  payment_status: string;
  payment_reference: string;
  paid_at: string | null;
  amount: number;
}> => {
  try {
    console.log('Getting booking status for:', bookingId);
    const response = await api.get(`/bookings/${bookingId}/status`);
    console.log('Booking status:', response.data);
    return response.data;
  } catch (error: any) {
    console.error('Error getting booking status:', error);
    throw error;
  }
};

export default api;