import { Button } from "./components/ui/button"
import { Navbar } from "./components/navbar"
import { Badge } from "./components/ui/badge"
import { CheckCircle2, ArrowRight, Play, BookOpen, Target, Award, Sparkles, ChevronRight, Video, FileText, BarChart3, ShieldCheck, Users, Star } from "lucide-react"
import Link from "next/link"
import { Suspense } from "react"
import Image from "next/image"

export default function LandingPage() {
  return (
    <Suspense fallback={null}>
      <div className="min-h-screen bg-gradient-to-b from-white to-slate-50/30">
        <Navbar />

        {/* Hero Section - Modern & Bold */}
        <section className="relative py-20 lg:py-32 overflow-hidden">
          <div className="container mx-auto px-4">
            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div className="flex flex-col gap-6">
                <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary/10 text-primary text-sm font-semibold w-fit border border-primary/20">
                  <Sparkles className="w-4 h-4" />
                  Cube Notes Grades 10–12
                </div>
                <h1 className="text-5xl lg:text-6xl font-bold tracking-tight text-slate-900 leading-[1.1]">
                  Online Tutoring for{" "}
                  <span className="bg-gradient-to-r from-primary to-primary/70 bg-clip-text text-transparent italic font-serif">
                    Grades 10–12
                  </span>
                  .
                </h1>
                <p className="text-lg text-slate-600 max-w-xl leading-relaxed">
                  Live classes, weekly assessments, and real results for Maths & Physical Science. Designed to help
                  learners master every dimension of learning.
                </p>
                <div className="flex flex-col sm:flex-row gap-4 mt-4">
                  <Button size="lg" className="h-14 px-8 text-lg gap-3 rounded-xl shadow-lg" asChild>
                    <Link href="/booking">
                      <Play className="w-5 h-5" />
                      Book a Class
                    </Link>
                  </Button>
                  <Button size="lg" variant="outline" className="h-14 px-8 text-lg rounded-xl border-slate-300 bg-transparent" asChild>
                    <Link href="/assessments">Free Diagnostic Test</Link>
                  </Button>
                </div>
                <div className="flex items-center gap-4 mt-8">
                  <div className="flex -space-x-3">
                    {[1, 2, 3, 4].map((i) => (
                      <div
                        key={i}
                        className="w-10 h-10 rounded-full border-2 border-white bg-gradient-to-br from-slate-100 to-slate-200 flex items-center justify-center text-xs font-semibold text-slate-700 shadow-sm"
                      >
                        U{i}
                      </div>
                    ))}
                  </div>
                  <p className="text-sm text-slate-600 font-medium">Trusted by 200+ parents in South Africa</p>
                </div>
              </div>

              {/* Modern Hero Visual */}
              <div className="relative flex justify-center lg:justify-end">
                <div className="relative w-full max-w-[500px] aspect-square rounded-3xl border border-slate-200 bg-white shadow-2xl overflow-hidden p-8">
                  <div className="absolute inset-0 bg-gradient-to-br from-primary/5 to-primary/10" />
                  <div className="relative w-full h-full flex flex-col items-center justify-center gap-6 p-8 bg-white/80 backdrop-blur-sm rounded-2xl border border-white/20">
                    <Video className="w-16 h-16 text-primary" />
                    <div className="space-y-2 text-center">
                      <div className="h-2 w-32 bg-slate-200 rounded-full mx-auto" />
                      <div className="h-2 w-24 bg-slate-100 rounded-full mx-auto" />
                    </div>
                    <div className="mt-4 p-6 bg-white rounded-xl shadow-sm border border-slate-100 w-full">
                      <div className="flex items-center justify-between mb-3">
                        <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                          Upcoming Session
                        </span>
                        <Badge variant="outline" className="text-xs h-6">
                          Live
                        </Badge>
                      </div>
                      <p className="text-lg font-bold text-slate-900">Maths: Grade 12 Calculus</p>
                      <p className="text-sm text-slate-600 mt-1">Starts in 15 mins</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Enhanced Feature Grid */}
        <section className="py-24 bg-white">
          <div className="container mx-auto px-4">
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
              {[
                {
                  title: "Curriculum-aligned content",
                  desc: "Every lesson is structured to meet educational standards for complete exam readiness.",
                  icon: ShieldCheck,
                  color: "from-blue-500 to-blue-400",
                },
                {
                  title: "Live interactive classes",
                  desc: "Small groups with digital whiteboards and instant tutor feedback during every session.",
                  icon: Video,
                  color: "from-primary to-primary/70",
                },
                {
                  title: "Marked assessments",
                  desc: "Weekly practice worksheets and monthly tests marked with detailed feedback.",
                  icon: FileText,
                  color: "from-emerald-500 to-emerald-400",
                },
                {
                  title: "Progress reports",
                  desc: "Monthly reports tracking attendance, scores, and focus areas for students and parents.",
                  icon: BarChart3,
                  color: "from-purple-500 to-purple-400",
                },
                {
                  title: "Study skills support",
                  desc: "Learn method-mark techniques and formula-sheet mastery for higher marks.",
                  icon: Users,
                  color: "from-orange-500 to-orange-400",
                },
                {
                  title: "Class recordings",
                  desc: "Missed a class? All sessions are recorded and available for unlimited replay.",
                  icon: Video,
                  color: "from-rose-500 to-rose-400",
                },
              ].map((feature, i) => (
                <div
                  key={i}
                  className="group p-8 rounded-2xl border border-slate-100 bg-white hover:shadow-xl hover:border-transparent transition-all duration-300"
                >
                  <div
                    className={`w-14 h-14 rounded-xl bg-gradient-to-br ${feature.color} flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-300 shadow-lg`}
                  >
                    <feature.icon className="w-7 h-7 text-white" />
                  </div>
                  <h3 className="text-xl font-bold text-slate-900 mb-3">{feature.title}</h3>
                  <p className="text-slate-600 leading-relaxed text-sm">{feature.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Modern Pricing Preview */}
        <section className="py-24 bg-gradient-to-b from-slate-50 to-white">
          <div className="container mx-auto px-4 max-w-4xl text-center">
            <h2 className="text-3xl font-bold text-slate-900 mb-4">Simple, Transparent Pricing</h2>
            <p className="text-slate-600 mb-12 italic">"Trusted by parents. Designed for results."</p>

            <div className="grid md:grid-cols-2 gap-8">
              <div className="p-10 rounded-3xl bg-white border border-slate-200 text-left relative overflow-hidden shadow-sm hover:shadow-xl transition-shadow">
                <h3 className="text-2xl font-bold text-slate-900 mb-3">Group Classes</h3>
                <p className="text-slate-500 text-sm mb-8">Small groups (5-10 learners)</p>
                <div className="flex items-baseline gap-2 mb-8">
                  <span className="text-4xl font-bold text-slate-900">R500</span>
                  <span className="text-slate-500">/ month / subject</span>
                </div>
                <ul className="space-y-4 mb-10 text-sm">
                  <li className="flex items-center gap-3">
                    <CheckCircle2 className="w-5 h-5 text-primary" />
                    <span className="text-slate-700">Weekly live sessions</span>
                  </li>
                  <li className="flex items-center gap-3">
                    <CheckCircle2 className="w-5 h-5 text-primary" />
                    <span className="text-slate-700">Marked assessments</span>
                  </li>
                  <li className="flex items-center gap-3">
                    <CheckCircle2 className="w-5 h-5 text-primary" />
                    <span className="text-slate-700">Session recordings</span>
                  </li>
                </ul>
                <Button className="w-full rounded-xl h-12 bg-transparent" variant="outline" asChild>
                  <Link href="/pricing">Learn More</Link>
                </Button>
              </div>

              <div className="p-10 rounded-3xl bg-gradient-to-br from-slate-900 to-slate-800 text-white text-left relative overflow-hidden shadow-xl">
                <div className="absolute top-6 right-6">
                  <Badge className="bg-primary text-white border-none">Most Popular</Badge>
                </div>
                <h3 className="text-2xl font-bold mb-3">One-on-One</h3>
                <p className="text-slate-300 text-sm mb-8">Personalized focus</p>
                <div className="flex items-baseline gap-2 mb-8">
                  <span className="text-4xl font-bold">R200</span>
                  <span className="text-slate-300">/ hour</span>
                </div>
                <ul className="space-y-4 mb-10 text-sm">
                  <li className="flex items-center gap-3">
                    <CheckCircle2 className="w-5 h-5 text-primary" />
                    <span>100% focused attention</span>
                  </li>
                  <li className="flex items-center gap-3">
                    <CheckCircle2 className="w-5 h-5 text-primary" />
                    <span>Custom learning pace</span>
                  </li>
                  <li className="flex items-center gap-3">
                    <CheckCircle2 className="w-5 h-5 text-primary" />
                    <span>Exam-ready techniques</span>
                  </li>
                </ul>
                <Button
                  className="w-full rounded-xl h-12 bg-primary hover:bg-primary/90 text-white shadow-lg"
                  asChild
                >
                  <Link href="/booking">Book Now</Link>
                </Button>
              </div>
            </div>
          </div>
        </section>

        {/* Footer with Cube Notes Logo - FIXED: No nested Links */}
        <footer className="py-20 bg-white">
          <div className="container mx-auto px-4 border-t pt-20">
            <div className="grid md:grid-cols-4 gap-12">
              <div className="col-span-2">
                <Link href="/" className="flex items-center gap-3 mb-6">
                  <Image 
                    src="/cube.png" 
                    alt="Cube Notes Logo"
                    width={140}
                    height={40}
                    className="h-auto"
                  />
                </Link>
                <p className="text-black/60 max-w-xs leading-relaxed">
                  Master every dimension of learning with professional Maths and Science tutoring.
                </p>
              </div>
              <div className="space-y-6">
                <h4 className="font-bold">Platform</h4>
                <ul className="space-y-4 text-sm text-black/60">
                  <li>
                    <Link href="/subjects" className="hover:text-primary transition-colors">
                      Subjects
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
                    <Link href="/booking" className="hover:text-primary transition-colors">
                      Book Now
                    </Link>
                  </li>
                </ul>
              </div>
              <div className="space-y-6">
                <h4 className="font-bold">Contact</h4>
                <ul className="space-y-4 text-sm text-black/60">
                  <li>support@cubenotes.za</li>
                  <li>WhatsApp Homework Support</li>
                  <li>Holiday Crash Courses</li>
                </ul>
              </div>
            </div>
            <div className="mt-20 pt-8 border-t text-xs text-black/40 flex justify-between items-center">
              <p>© 2026 Cube Notes. All rights reserved.</p>
              <div className="flex gap-6">
                <a href="#" className="hover:text-black">
                  Privacy
                </a>
                <a href="#" className="hover:text-black">
                  Terms
                </a>
              </div>
            </div>
          </div>
        </footer>
      </div>
    </Suspense>
  )
}