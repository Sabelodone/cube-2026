import { TutoringNav } from "../components/tutoring-nav"
import { Card, CardContent } from "../components/ui/card"
import { Badge } from "../components/ui/badge"
import { Button } from "../components/ui/button"
import { Clock, BookOpen, Video, FileText, ArrowRight, BarChart3 } from "lucide-react"
import Link from "next/link"
import { Suspense } from "react"

export default function LearnerDashboard() {
  const upcomingSessions = [
    { id: 1, subject: "Maths", topic: "Calculus", date: "Today", time: "16:00", tutor: "Mr. Smith" },
    { id: 2, subject: "Phys Science", topic: "Kinematics", date: "Thursday", time: "17:30", tutor: "Dr. Khoza" },
  ]

  const assessments = [
    { id: 1, title: "Algebra Worksheet", score: "85%", status: "Marked" },
    { id: 2, title: "Physics Quiz 1", score: "--", status: "Pending" },
  ]

  return (
    <Suspense fallback={null}>
      <div className="min-h-screen bg-slate-50/50">
        <TutoringNav />

        <div className="container mx-auto px-4 py-12 max-w-7xl">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-12">
            <div>
              <h1 className="text-3xl font-bold italic">Hello, Learner</h1>
              <p className="text-black/60 font-medium">You have a Maths session starting in 2 hours.</p>
            </div>
            <Button className="rounded-full gap-2 px-8 h-12" asChild>
              <Link href="/booking">Book New Class</Link>
            </Button>
          </div>

          <div className="grid lg:grid-cols-3 gap-8">
            {/* Left: Upcoming & Assessments */}
            <div className="lg:col-span-2 space-y-8">
              <section className="space-y-4">
                <h3 className="font-bold text-xl flex items-center gap-2">
                  <Video className="w-5 h-5 text-primary" /> Upcoming Sessions
                </h3>
                <div className="grid gap-4">
                  {upcomingSessions.map((session) => (
                    <Card key={session.id} className="rounded-2xl border-slate-200 bg-white shadow-none">
                      <CardContent className="p-6">
                        <div className="flex items-center justify-between">
                          <div className="space-y-1">
                            <div className="flex items-center gap-2">
                              <Badge variant="outline" className="text-[10px] uppercase font-bold text-black/40">
                                {session.subject}
                              </Badge>
                              <h4 className="font-bold">{session.topic}</h4>
                            </div>
                            <div className="flex items-center gap-4 text-sm text-black/60">
                              <span className="flex items-center gap-1">
                                <Clock className="w-4 h-4" /> {session.date}, {session.time}
                              </span>
                              <span>Tutor: {session.tutor}</span>
                            </div>
                          </div>
                          <Button size="sm" className="rounded-full px-6">
                            Join Class
                          </Button>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </section>

              <section className="space-y-4">
                <h3 className="font-bold text-xl flex items-center gap-2">
                  <FileText className="w-5 h-5 text-primary" /> My Assessments
                </h3>
                <div className="grid sm:grid-cols-2 gap-4">
                  {assessments.map((assessment) => (
                    <Card key={assessment.id} className="rounded-2xl border-slate-200 bg-white shadow-none">
                      <CardContent className="p-6 flex items-center justify-between">
                        <div className="space-y-1">
                          <p className="font-bold">{assessment.title}</p>
                          <p className="text-sm text-black/40">{assessment.status}</p>
                        </div>
                        <div className="text-right">
                          <p className="text-xl font-bold italic text-primary">{assessment.score}</p>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </section>
            </div>

            {/* Right: Progress & Resources */}
            <div className="space-y-8">
              <Card className="rounded-[2.5rem] bg-black text-white p-8 border-none shadow-xl">
                <CardContent className="p-0 space-y-6">
                  <div className="flex items-center justify-between">
                    <h3 className="font-bold italic">Monthly Progress</h3>
                    <BarChart3 className="w-5 h-5 text-primary" />
                  </div>
                  <div className="space-y-4">
                    <div className="space-y-2">
                      <div className="flex justify-between text-xs font-bold uppercase tracking-widest text-white/40">
                        <span>Attendance</span>
                        <span>92%</span>
                      </div>
                      <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                        <div className="h-full bg-primary w-[92%]" />
                      </div>
                    </div>
                    <div className="space-y-2">
                      <div className="flex justify-between text-xs font-bold uppercase tracking-widest text-white/40">
                        <span>Maths Score</span>
                        <span>78%</span>
                      </div>
                      <div className="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                        <div className="h-full bg-green-400 w-[78%]" />
                      </div>
                    </div>
                  </div>
                  <Button
                    variant="outline"
                    className="w-full rounded-full border-white/20 hover:bg-white/10 text-white bg-transparent text-sm"
                  >
                    View Full Parent Report
                  </Button>
                </CardContent>
              </Card>

              <div className="p-8 rounded-[2.5rem] border border-slate-200 bg-white space-y-6">
                <div className="flex items-center gap-2 font-bold italic text-lg">
                  <BookOpen className="w-5 h-5 text-primary" />
                  Study Resources
                </div>
                <ul className="space-y-4 text-sm text-black/60">
                  <li className="flex items-center gap-2 hover:text-black cursor-pointer group">
                    <ArrowRight className="w-3 h-3 group-hover:translate-x-1 transition-transform" />
                    NSC Maths Formula Sheet Mastery
                  </li>
                  <li className="flex items-center gap-2 hover:text-black cursor-pointer group">
                    <ArrowRight className="w-3 h-3 group-hover:translate-x-1 transition-transform" />
                    Physics Definitions Cheat Sheet
                  </li>
                  <li className="flex items-center gap-2 hover:text-black cursor-pointer group">
                    <ArrowRight className="w-3 h-3 group-hover:translate-x-1 transition-transform" />
                    How to gain method marks
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Suspense>
  )
}