"use client"

import type React from "react"

import { useState } from "react"
import Link from "next/link"
import { Button } from "../components/ui/button"
import { Input } from "../components/ui/input"
import { GraduationCap, ArrowLeft, Mail } from "lucide-react"

export default function ForgotPasswordPage() {
  const [submitted, setSubmitted] = useState(false)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setSubmitted(true)
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-8">
      <div className="w-full max-w-sm">
        <div className="mb-8 flex justify-center">
          <Link href="/" className="flex items-center gap-2 font-serif text-2xl font-bold tracking-tight">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-600 text-white">
              <GraduationCap className="h-6 w-6" />
            </div>
            <span>CAPS Analyst</span>
          </Link>
        </div>

        <div className="rounded-2xl bg-white p-8 shadow-xl border border-slate-100">
          {!submitted ? (
            <>
              <div className="mb-6 text-center">
                <h1 className="font-serif text-2xl font-bold text-slate-900">Forgot password?</h1>
                <p className="mt-2 text-sm text-slate-600">
                  No worries! Enter your email and we&apos;ll send you a link to reset it.
                </p>
              </div>

              <form onSubmit={handleSubmit} className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium leading-none text-slate-700">Email address</label>
                  <Input
                    type="email"
                    placeholder="name@example.com"
                    required
                    className="border-slate-200 focus-visible:ring-emerald-600"
                  />
                </div>
                <Button type="submit" className="w-full bg-emerald-600 font-semibold text-white hover:bg-emerald-700">
                  Send Reset Link
                </Button>
              </form>
            </>
          ) : (
            <div className="text-center">
              <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-emerald-50 text-emerald-600">
                <Mail className="h-8 w-8" />
              </div>
              <h1 className="font-serif text-2xl font-bold text-slate-900">Check your email</h1>
              <p className="mt-2 text-sm text-slate-600">
                We&apos;ve sent a password reset link to your email address.
              </p>
              <Button
                onClick={() => setSubmitted(false)}
                variant="outline"
                className="mt-6 w-full border-slate-200 hover:bg-slate-50"
              >
                Resend link
              </Button>
            </div>
          )}

          <div className="mt-8 text-center">
            <Link
              href="/login"
              className="inline-flex items-center text-sm font-semibold text-emerald-600 hover:text-emerald-700"
            >
              <ArrowLeft className="mr-2 h-4 w-4" />
              Back to login
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}
