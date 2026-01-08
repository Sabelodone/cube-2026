"use client"

import * as React from "react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { cn } from "@/app/components/lib/utils"
import { Button } from "../components/ui/button"
import { ShieldCheck, Menu, X } from "lucide-react"

const navLinks = [
  { href: "/subjects", label: "Subjects" },
  { href: "/curriculum", label: "Curriculum" }, // added Curriculum
  { href: "/exam-support", label: "Exam Hub" }, // added Exam Hub
  { href: "/how-it-works", label: "How It Works" },
  { href: "/pricing", label: "Pricing" },
  { href: "/blog", label: "Blog" },
]

export function TutoringNav() {
  const [isOpen, setIsOpen] = React.useState(false)
  const pathname = usePathname()

  return (
    <nav className="sticky top-0 z-50 w-full border-b bg-white/80 backdrop-blur-md">
      <div className="container mx-auto px-4 h-16 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2 font-bold text-xl">
          <ShieldCheck className="h-6 w-6 text-primary" />
          <span className="italic font-serif">CAPS Tutor</span>
        </Link>

        {/* Desktop Nav */}
        <div className="hidden md:flex items-center gap-8">
          {navLinks.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={cn(
                "text-sm font-medium transition-colors hover:text-primary",
                pathname === link.href ? "text-primary" : "text-black/60",
              )}
            >
              {link.label}
            </Link>
          ))}
          <div className="flex items-center gap-3">
            <Link
              href="/dashboard"
              className={cn(
                "text-sm font-medium transition-colors hover:text-primary",
                pathname.startsWith("/dashboard") ? "text-primary" : "text-black/60",
              )}
            >
              Dashboard
            </Link>
            <Button size="sm" className="rounded-full px-6" asChild>
              <Link href="/booking">Book a Class</Link>
            </Button>
          </div>
        </div>

        {/* Mobile Toggle */}
        <button className="md:hidden" onClick={() => setIsOpen(!isOpen)}>
          {isOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </div>

      {/* Mobile Nav */}
      {isOpen && (
        <div className="md:hidden border-t bg-white p-4 flex flex-col gap-4 animate-in slide-in-from-top duration-300">
          {navLinks.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={cn("text-lg font-medium", pathname === link.href ? "text-primary" : "text-black/60")}
              onClick={() => setIsOpen(false)}
            >
              {link.label}
            </Link>
          ))}
          <Link
            href="/dashboard"
            className={cn("text-lg font-medium", pathname.startsWith("/dashboard") ? "text-primary" : "text-black/60")}
            onClick={() => setIsOpen(false)}
          >
            Dashboard
          </Link>
          <Button size="lg" className="rounded-full w-full" asChild onClick={() => setIsOpen(false)}>
            <Link href="/booking">Book a Class</Link>
          </Button>
        </div>
      )}
    </nav>
  )
}

export default TutoringNav
