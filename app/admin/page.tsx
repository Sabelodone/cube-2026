import { cn } from "../components/lib/utils"
import { TutoringNav } from "../components/tutoring-nav"
import { Card, CardContent } from "../components/ui/card"
import { Badge } from "../components/ui/badge"
import { Button } from "../components/ui/button"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "../components/ui/table"
import { Users, Calendar, Plus, Download, Search, Settings, BarChart3 } from "lucide-react"
import { Suspense } from "react"

export default function AdminDashboard() {
  const stats = [
    { label: "Active Learners", value: "248", icon: Users },
    { label: "Booked Sessions", value: "1,204", icon: Calendar },
    { label: "Average Score", value: "76%", icon: BarChart3 },
  ]

  const recentBookings = [
    { id: 1, learner: "Sipho M.", subject: "Maths (G12)", date: "Today, 16:00", status: "Paid", type: "Group" },
    { id: 2, learner: "Lerato K.", subject: "Science (G11)", date: "Today, 17:30", status: "Pending", type: "Private" },
    { id: 3, learner: "David W.", subject: "Maths (G10)", date: "Tomorrow, 15:00", status: "Paid", type: "Group" },
  ]

  return (
    <Suspense fallback={null}>
      <div className="min-h-screen bg-slate-50/50">
        <TutoringNav />

        <div className="container mx-auto px-4 py-12 max-w-7xl">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 mb-12">
            <div>
              <h1 className="text-3xl font-bold italic">Admin Overview</h1>
              <p className="text-black/60 font-medium">Managing 12 active tutors across Gauteng & Cape Town</p>
            </div>
            <div className="flex gap-3">
              <Button variant="outline" className="rounded-full gap-2 border-slate-200 bg-transparent">
                <Download className="w-4 h-4" /> Export
              </Button>
              <Button className="rounded-full gap-2">
                <Plus className="w-4 h-4" /> New Session
              </Button>
            </div>
          </div>

          {/* Stats Grid */}
          <div className="grid sm:grid-cols-3 gap-6 mb-12">
            {stats.map((stat, i) => (
              <Card key={i} className="rounded-3xl border-slate-200 bg-white shadow-none">
                <CardContent className="p-8">
                  <div className="flex items-center gap-4">
                    <div className="w-12 h-12 rounded-2xl bg-slate-50 flex items-center justify-center">
                      <stat.icon className="w-6 h-6 text-primary" />
                    </div>
                    <div>
                      <p className="text-xs font-bold uppercase tracking-widest text-black/40">{stat.label}</p>
                      <p className="text-3xl font-bold italic">{stat.value}</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>

          <div className="grid lg:grid-cols-3 gap-12">
            {/* Main Table: Left */}
            <div className="lg:col-span-2 space-y-6">
              <div className="flex items-center justify-between">
                <h3 className="text-xl font-bold">Recent Bookings</h3>
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-black/20" />
                  <input
                    type="text"
                    placeholder="Search bookings..."
                    className="pl-10 pr-4 py-2 rounded-full border border-slate-200 bg-white text-sm w-64 focus:outline-none focus:ring-2 focus:ring-primary/20"
                  />
                </div>
              </div>

              <div className="rounded-3xl border border-slate-200 bg-white overflow-hidden">
                <Table>
                  <TableHeader className="bg-slate-50">
                    <TableRow className="hover:bg-transparent border-slate-100">
                      <TableHead className="font-bold text-black/60 px-8">Learner</TableHead>
                      <TableHead className="font-bold text-black/60">Subject</TableHead>
                      <TableHead className="font-bold text-black/60">Date & Time</TableHead>
                      <TableHead className="font-bold text-black/60">Status</TableHead>
                      <TableHead className="text-right px-8"></TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {recentBookings.map((booking) => (
                      <TableRow key={booking.id} className="hover:bg-slate-50/50 border-slate-100">
                        <TableCell className="font-medium px-8">{booking.learner}</TableCell>
                        <TableCell>
                          <Badge variant="outline" className="rounded-full border-slate-200 text-black/60 font-normal">
                            {booking.subject}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-sm text-black/60">{booking.date}</TableCell>
                        <TableCell>
                          <span
                            className={cn(
                              "text-xs font-bold uppercase tracking-widest",
                              booking.status === "Paid" ? "text-primary" : "text-amber-500",
                            )}
                          >
                            {booking.status}
                          </span>
                        </TableCell>
                        <TableCell className="text-right px-8">
                          <Button variant="ghost" size="icon" className="text-black/20 hover:text-black">
                            <Settings className="w-4 h-4" />
                          </Button>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            </div>

            {/* Quick Actions Sidebar */}
            <div className="space-y-8">
              <div className="p-8 rounded-[2.5rem] bg-black text-white space-y-8 shadow-xl">
                <h3 className="font-bold text-lg italic">Quick Management</h3>
                <div className="grid gap-4">
                  <Button
                    variant="outline"
                    className="w-full justify-start rounded-full border-white/20 hover:bg-white/10 text-white bg-transparent"
                  >
                    <Plus className="w-4 h-4 mr-2" /> Upload Assessments
                  </Button>
                  <Button
                    variant="outline"
                    className="w-full justify-start rounded-full border-white/20 hover:bg-white/10 text-white bg-transparent"
                  >
                    <BarChart3 className="w-4 h-4 mr-2" /> Generate Monthly Reports
                  </Button>
                  <Button
                    variant="outline"
                    className="w-full justify-start rounded-full border-white/20 hover:bg-white/10 text-white bg-transparent"
                  >
                    <Users className="w-4 h-4 mr-2" /> Manage Tutors
                  </Button>
                </div>
              </div>

              <div className="p-8 rounded-[2.5rem] border border-slate-200 bg-white">
                <h4 className="font-bold mb-4">Capacity Alert</h4>
                <p className="text-sm text-black/60 leading-relaxed">
                  Grade 12 Maths Tuesday (16:00) is currently at 9/10 capacity.
                </p>
                <Button variant="link" className="p-0 text-primary h-auto mt-4 font-bold">
                  Manage Spots →
                </Button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Suspense>
  )
}
