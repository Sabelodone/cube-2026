import Link from "next/link"
import { Button } from "../components/ui/button"
import Image from "next/image"

export function Navbar() {
  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container mx-auto flex h-16 items-center justify-between px-4">
        <Link href="/" className="flex items-center">
          {/* Cube Notes Logo */}
          <Image 
            src="/cube.png" 
            alt="Cube Notes Logo"
            width={140}
            height={40}
            className="h-auto"
            priority
          />
        </Link>
        <nav className="hidden md:flex items-center space-x-8 text-sm font-medium">
          <Link href="/subjects" className="transition-colors hover:text-primary text-slate-700">
            Subjects
          </Link>
          <Link href="/how-it-works" className="transition-colors hover:text-primary text-slate-700">
            How It Works
          </Link>
          <Link href="/pricing" className="transition-colors hover:text-primary text-slate-700">
            Pricing
          </Link>
          <Link href="/assessments" className="transition-colors hover:text-primary text-slate-700">
            Assessments
          </Link>
          <Link href="/resources" className="transition-colors hover:text-primary text-slate-700">
            Resources
          </Link>
        </nav>
        <div className="flex items-center space-x-4">
          <Link href="/login">
            <Button variant="ghost" className="font-medium">
              Sign In
            </Button>
          </Link>
          <Link href="/booking">
            <Button variant="default" className="rounded-full px-6 font-semibold">
              Book a Class
            </Button>
          </Link>
        </div>
      </div>
    </header>
  )
}