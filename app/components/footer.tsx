import Link from "next/link"

export function Footer() {
  return (
    <footer className="border-t bg-muted/30">
      <div className="container mx-auto px-4 py-12">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
          <div className="col-span-2">
            <Link href="/" className="font-serif text-2xl font-bold">
              CAPS<span className="text-primary">Tutor</span>
            </Link>
            <p className="mt-4 text-sm text-muted-foreground max-w-xs">
              Providing world-class online tutoring for South African learners in Grades 10–12. Focused on results,
              driven by confidence.
            </p>
          </div>
          <div>
            <h4 className="font-semibold mb-4">Platform</h4>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li>
                <Link href="/subjects" className="hover:text-primary transition-colors">
                  Subjects
                </Link>
              </li>
              <li>
                <Link href="/curriculum" className="hover:text-primary transition-colors">
                  Curriculum Map
                </Link>
              </li>
              <li>
                <Link href="/how-it-works" className="hover:text-primary transition-colors">
                  How It Works
                </Link>
              </li>
              <li>
                <Link href="/pricing" className="hover:text-primary transition-colors">
                  Pricing
                </Link>
              </li>
              <li>
                <Link href="/blog" className="hover:text-primary transition-colors">
                  Academic Blog
                </Link>
              </li>
            </ul>
          </div>
          <div>
            <h4 className="font-semibold mb-4">Support</h4>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li>
                <Link href="/dashboard/assessments" className="hover:text-primary transition-colors">
                  Assessments
                </Link>
              </li>
              <li>
                <Link href="/exam-support" className="hover:text-primary transition-colors">
                  Exam Support Hub
                </Link>
              </li>
              <li>
                <Link href="/dashboard/progress" className="hover:text-primary transition-colors">
                  Progress Tracking
                </Link>
              </li>
              <li>
                <Link href="/dashboard" className="hover:text-primary transition-colors">
                  Student Dashboard
                </Link>
              </li>
              <li>
                <Link href="/admin" className="hover:text-primary transition-colors">
                  Admin Portal
                </Link>
              </li>
            </ul>
          </div>
        </div>
        <div className="mt-12 pt-8 border-t text-center text-xs text-muted-foreground">
          © {new Date().getFullYear()} CAPS Tutor. Designed for results. Trusted by parents.
        </div>
      </div>
    </footer>
  )
}

export default Footer
