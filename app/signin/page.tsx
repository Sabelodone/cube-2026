"use client"

import type React from "react"

import { useState } from "react"
import Link from "next/link"
import { Button } from "../components/ui/button"
import { Input } from "../components/ui/input"
import { useAuth } from "../hooks/use-auth"
import { GraduationCap, ArrowRight, CheckCircle2 } from "lucide-react"

export default function SignupPage() {
  const [name, setName] = useState("")
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const { signup } = useAuth()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    await signup(name, email, password)
  }

  return (
    <div className="flex min-h-screen">
      <div className="flex flex-1 flex-col justify-center px-8 py-12 lg:px-24">
        <div className="mx-auto w-full max-w-sm">
          <Link href="/" className="mb-8 flex items-center gap-2 font-serif text-2xl font-bold tracking-tight">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-600 text-white">
              <GraduationCap className="h-6 w-6" />
            </div>
            <span>CAPS Analyst</span>
          </Link>

          <div className="mb-8">
            <h1 className="font-serif text-3xl font-bold tracking-tight text-slate-900">Start your journey</h1>
            <p className="mt-2 text-slate-600">Join thousands of South African learners achieving academic success.</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-medium leading-none text-slate-700">Full Name</label>
              <Input
                type="text"
                placeholder="John Doe"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="border-slate-200 focus-visible:ring-emerald-600"
              />
            </div>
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
              <label className="text-sm font-medium leading-none text-slate-700">Password</label>
              <Input
                type="password"
                placeholder="Min. 8 characters"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="border-slate-200 focus-visible:ring-emerald-600"
              />
            </div>
            <Button type="submit" className="w-full bg-emerald-600 font-semibold text-white hover:bg-emerald-700">
              Create Account
              <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </form>

          <p className="mt-8 text-center text-sm text-slate-600">
            Already have an account?{" "}
            <Link
              href="/login"
              title="Login to your account"
              className="font-semibold text-emerald-600 hover:text-emerald-700"
            >
              Sign in here
            </Link>
          </p>
        </div>
      </div>

      <div className="hidden bg-emerald-600 lg:flex lg:flex-1 lg:items-center lg:justify-center">
        <div className="max-w-md p-12 text-white">
          <h2 className="font-serif text-4xl font-bold mb-8">What you get when you join:</h2>
          <ul className="space-y-6">
            {[
              "Personalized CAPS topic progression",
              "Access to all NSC past papers",
              "Real-time exam readiness analytics",
              "Expert tutor sessions and assessments",
            ].map((feature, i) => (
              <li key={i} className="flex items-start gap-3 text-lg font-medium opacity-90">
                <CheckCircle2 className="mt-1 h-6 w-6 flex-shrink-0" />
                <span>{feature}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  )
}
