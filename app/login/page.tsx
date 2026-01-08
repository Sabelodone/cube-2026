"use client"

import type React from "react"

import { useState } from "react"
import Link from "next/link"
import { Button } from "../components/ui/button"
import { Input } from "../components/ui/input"
import { useAuth } from "../hooks/use-auth"
import { GraduationCap, ArrowRight } from "lucide-react"

export default function LoginPage() {
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const { login } = useAuth()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    await login(email, password)
  }

  return (
    <div className="flex min-h-screen">
      {/* Left Side - Form */}
      <div className="flex flex-1 flex-col justify-center px-8 py-12 lg:px-24">
        <div className="mx-auto w-full max-w-sm">
          <Link href="/" className="mb-8 flex items-center gap-2 font-serif text-2xl font-bold tracking-tight">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-600 text-white">
              <GraduationCap className="h-6 w-6" />
            </div>
            <span>CAPS Analyst</span>
          </Link>

          <div className="mb-8">
            <h1 className="font-serif text-3xl font-bold tracking-tight text-slate-900">Welcome back</h1>
            <p className="mt-2 text-slate-600">Enter your credentials to access your academic dashboard.</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-medium leading-none text-slate-700">Email address</label>
              <Input
                type="email"
                placeholder="name@example.com"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="border-slate-200 focus-visible:ring-emerald-600"
              />
            </div>
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-sm font-medium leading-none text-slate-700">Password</label>
                <Link
                  href="/forgot-password"
                  title="Reset your password"
                  className="text-xs font-medium text-emerald-600 hover:text-emerald-700"
                >
                  Forgot password?
                </Link>
              </div>
              <Input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="border-slate-200 focus-visible:ring-emerald-600"
              />
            </div>
            <Button type="submit" className="w-full bg-emerald-600 font-semibold text-white hover:bg-emerald-700">
              Sign In
              <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </form>

          <p className="mt-8 text-center text-sm text-slate-600">
            Don&apos;t have an account?{" "}
            <Link
              href="/signup"
              title="Create a new account"
              className="font-semibold text-emerald-600 hover:text-emerald-700"
            >
              Sign up for free
            </Link>
          </p>
        </div>
      </div>

      {/* Right Side - Visual/Social Proof */}
      <div className="hidden bg-slate-50 lg:flex lg:flex-1 lg:items-center lg:justify-center lg:bg-[url('/academic-pattern-minimalist.jpg')] lg:bg-cover">
        <div className="max-w-md rounded-2xl bg-white/80 p-12 shadow-2xl backdrop-blur-sm border border-slate-100">
          <blockquote className="space-y-4 text-slate-900">
            <p className="text-2xl font-medium leading-relaxed italic">
              &quot;The personalized study plans helped me improve my Maths marks from 60% to 85% in just one
              term.&quot;
            </p>
            <footer className="text-sm font-semibold tracking-wide text-slate-500 uppercase">
              &mdash; Lerato M., Grade 12 Learner
            </footer>
          </blockquote>
        </div>
      </div>
    </div>
  )
}
