import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../../components/ui/card"
import { Badge } from "../../components/ui/badge"
import { Button } from "../../components/ui/button"
import { FileText } from "lucide-react"

export default function AssessmentsPage() {
  return (
    <div className="flex flex-col gap-6 p-6">
      <div className="flex flex-col gap-2">
        <h1 className="text-3xl font-bold tracking-tight">Assessments & Exams</h1>
        <p className="text-muted-foreground">Manage your tests, exam prep, and diagnostic assessments.</p>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {/* Supabase-style Bento Cards */}
        <Card className="md:col-span-2 lg:col-span-2 bg-muted/20 border-none overflow-hidden group">
          <CardHeader className="relative z-10">
            <Badge className="w-fit mb-2 bg-primary/10 text-primary border-none hover:bg-primary/20">Upcoming</Badge>
            <CardTitle className="text-2xl">Maths Paper 1 Mock Exam</CardTitle>
            <CardDescription className="max-w-md">
              Complete this simulated Grade 12 Paper 1 exam to get your readiness score and personalized revision plan.
            </CardDescription>
          </CardHeader>
          <CardContent className="relative z-10 flex gap-4 mt-4">
            <Button className="bg-primary hover:bg-primary/90 text-white">Start Exam</Button>
            <Button variant="outline" className="border-border hover:bg-muted bg-transparent">
              View Syllabus
            </Button>
          </CardContent>
          {/* Decorative Illustration Background */}
          <div className="absolute top-0 right-0 w-64 h-full bg-gradient-to-l from-primary/5 to-transparent pointer-events-none" />
          <div className="absolute -bottom-8 -right-8 opacity-10 group-hover:opacity-20 transition-opacity">
            <FileText className="w-48 h-48 text-primary" />
          </div>
        </Card>

        <Card className="bg-primary text-primary-foreground border-none shadow-lg">
          <CardHeader>
            <CardTitle>Free Diagnostic</CardTitle>
            <CardDescription className="text-primary-foreground/70">
              Not sure where you stand? Take our 20-minute CAPS diagnostic.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button className="w-full bg-white text-primary hover:bg-white/90">Take Diagnostic</Button>
          </CardContent>
        </Card>

        <Card className="border-none bg-muted/20">
          <CardHeader>
            <CardTitle className="text-lg">Recent Results</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {[
              { title: "Algebra Quiz", score: "18/20", date: "2 days ago", type: "Maths" },
              { title: "Physics Test", score: "82%", date: "1 week ago", type: "Science" },
              { title: "Essay Draft", score: "Feedback Ready", date: "3 days ago", type: "English" },
            ].map((res) => (
              <div
                key={res.title}
                className="flex items-center justify-between p-3 rounded-lg bg-background border border-border/50"
              >
                <div className="space-y-1">
                  <p className="text-sm font-medium">{res.title}</p>
                  <p className="text-xs text-muted-foreground">{res.date}</p>
                </div>
                <Badge variant="secondary" className="font-mono">
                  {res.score}
                </Badge>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
