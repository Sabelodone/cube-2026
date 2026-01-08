import { TutoringNav } from "../components/tutoring-nav"
import { Badge } from "../components/ui/badge"
import { Button } from "../components/ui/button"
import { Calendar, Clock, ArrowRight, Search, Tag, ShieldCheck } from "lucide-react"
import Link from "next/link"
import Image from "next/image"

const categories = ["All", "Maths", "Physical Science", "Study Tips", "Exam Prep", "CAPS News"]

const posts = [
  {
    title: "Mastering Calculus: Top 5 Method Marks to Never Miss",
    excerpt: "Learn the specific steps DBE markers look for in your Grade 12 Calculus section to maximize your score.",
    category: "Maths",
    date: "May 15, 2026",
    readTime: "6 min read",
    image: "/calculus-exam-paper-marked.jpg.png ",
  },
  {
    title: "Physical Science Paper 1: How to Draw Perfect Vector Diagrams",
    excerpt: "Avoid common mistakes in Newton's Laws by following this simple 4-step vector construction guide.",
    category: "Physical Science",
    date: "May 12, 2026",
    readTime: "8 min read",
    image: "/physics-diagram-whiteboard.jpg",
  },
  {
    title: "The 3-Month Exam Countdown: A CAPS Term Plan",
    excerpt: "Don't leave revision to the last minute. Here is a week-by-week guide to finishing your syllabus early.",
    category: "Exam Prep",
    date: "May 10, 2026",
    readTime: "10 min read",
    image: "/calendar-and-study-plan.jpg",
  },
  {
    title: "Why Active Recall is Better Than Rereading Your Textbook",
    excerpt:
      "Scientific study techniques specifically tailored for high-volume subjects like Life Sciences and History.",
    category: "Study Tips",
    date: "May 08, 2026",
    readTime: "5 min read",
    image: "/student-flashcards.png",
  },
]

export default function BlogPage() {
  return (
    <div className="min-h-screen bg-white">
      <TutoringNav />

      {/* Header */}
      <header className="py-20 border-b">
        <div className="container mx-auto px-4 text-center max-w-3xl">
          <Badge variant="outline" className="mb-4 border-primary text-primary">
            Academic Insights
          </Badge>
          <h1 className="text-4xl md:text-6xl font-bold tracking-tight text-black leading-tight mb-6">
            Everything you need to <span className="italic font-serif text-primary">ace your exams</span>.
          </h1>
          <p className="text-xl text-black/60 leading-relaxed">
            Exam techniques, subject breakdowns, and the latest South African curriculum updates from our lead tutors.
          </p>

          <div className="mt-12 relative max-w-md mx-auto">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-black/40" />
            <input
              type="text"
              placeholder="Search articles..."
              className="w-full h-12 pl-12 pr-4 rounded-full border border-slate-200 bg-slate-50 focus:outline-none focus:ring-2 focus:ring-primary/20 transition-all"
            />
          </div>
        </div>
      </header>

      {/* Categories */}
      <div className="sticky top-16 z-40 bg-white/95 backdrop-blur-md border-b">
        <div className="container mx-auto px-4 py-4 flex items-center justify-center gap-2 overflow-x-auto no-scrollbar">
          {categories.map((cat) => (
            <button
              key={cat}
              className="px-4 py-1.5 rounded-full text-sm font-medium whitespace-nowrap border border-transparent transition-all hover:bg-slate-100 data-[active=true]:bg-black data-[active=true]:text-white data-[active=true]:border-black"
              data-active={cat === "All"}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      <main className="container mx-auto px-4 py-16">
        {/* Featured Post */}
        {posts
          .filter((p) => p.featured)
          .map((post) => (
            <section key={post.title} className="mb-20">
              <Link
                href="/blog/calculus-mastery"
                className="group grid lg:grid-cols-2 gap-12 items-center bg-slate-50 rounded-[2rem] overflow-hidden border border-slate-100 transition-all hover:shadow-2xl hover:border-transparent"
              >
                <div className="relative aspect-[4/3] lg:aspect-square">
                  <Image
                    src={post.image || "/placeholder.svg"}
                    alt={post.title}
                    fill
                    className="object-cover transition-transform duration-500 group-hover:scale-105"
                  />
                </div>
                <div className="p-8 lg:p-12">
                  <div className="flex items-center gap-3 mb-6">
                    <Badge className="bg-primary text-white border-none">{post.category}</Badge>
                    <span className="text-sm text-black/40 flex items-center gap-1">
                      <Clock className="w-3 h-3" /> {post.readTime}
                    </span>
                  </div>
                  <h2 className="text-3xl md:text-5xl font-bold mb-6 leading-tight group-hover:text-primary transition-colors italic font-serif">
                    {post.title}
                  </h2>
                  <p className="text-lg text-black/60 mb-8 leading-relaxed">{post.excerpt}</p>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-full bg-slate-200" />
                      <div className="text-sm">
                        <p className="font-bold">Lead Tutor: Sarah M.</p>
                        <p className="text-black/40">{post.date}</p>
                      </div>
                    </div>
                    <Button variant="ghost" className="rounded-full group-hover:bg-primary group-hover:text-white">
                      Read Story <ArrowRight className="ml-2 w-4 h-4" />
                    </Button>
                  </div>
                </div>
              </Link>
            </section>
          ))}

        {/* Regular Posts Grid */}
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-12">
          {posts
            .filter((p) => !p.featured)
            .map((post) => (
              <Link key={post.title} href="#" className="group">
                <article className="flex flex-col h-full">
                  <div className="relative aspect-[16/10] rounded-2xl overflow-hidden mb-6 border border-slate-100">
                    <Image
                      src={post.image || "/placeholder.svg"}
                      alt={post.title}
                      fill
                      className="object-cover transition-transform duration-500 group-hover:scale-110"
                    />
                    <div className="absolute top-4 left-4">
                      <Badge className="bg-white/90 backdrop-blur text-black border-none hover:bg-white">
                        {post.category}
                      </Badge>
                    </div>
                  </div>
                  <h3 className="text-2xl font-bold mb-4 group-hover:text-primary transition-colors leading-snug">
                    {post.title}
                  </h3>
                  <p className="text-black/60 text-sm leading-relaxed mb-6 flex-grow">{post.excerpt}</p>
                  <div className="flex items-center justify-between pt-6 border-t border-slate-100">
                    <div className="text-xs text-black/40 flex items-center gap-4">
                      <span className="flex items-center gap-1">
                        <Calendar className="w-3 h-3" /> {post.date}
                      </span>
                      <span className="flex items-center gap-1">
                        <Clock className="w-3 h-3" /> {post.readTime}
                      </span>
                    </div>
                    <div className="w-8 h-8 rounded-full bg-slate-100 flex items-center justify-center group-hover:bg-primary group-hover:text-white transition-all">
                      <ArrowRight className="w-4 h-4" />
                    </div>
                  </div>
                </article>
              </Link>
            ))}
        </div>

        {/* Newsletter Callout */}
        <section className="mt-32 p-12 lg:p-20 rounded-[3rem] bg-black text-white relative overflow-hidden">
          <div className="relative z-10 max-w-2xl">
            <h2 className="text-3xl md:text-5xl font-bold mb-6 italic font-serif">
              Join 1,000+ South African <span className="text-primary italic">learners & parents</span>.
            </h2>
            <p className="text-lg text-white/60 mb-10 leading-relaxed">
              Get weekly CAPS curriculum updates, free practice worksheets, and exam countdown reminders delivered to
              your inbox.
            </p>
            <form className="flex flex-col sm:flex-row gap-4">
              <input
                type="email"
                placeholder="Enter your email"
                className="flex-grow h-14 rounded-full bg-white/10 border border-white/20 px-6 focus:outline-none focus:ring-2 focus:ring-primary/40 transition-all text-white placeholder:text-white/40"
              />
              <Button className="h-14 px-8 rounded-full bg-primary hover:bg-green-600 text-white font-bold text-lg">
                Subscribe
              </Button>
            </form>
          </div>
          {/* Abstract Visual Elements */}
          <div className="absolute -right-20 -bottom-20 w-80 h-80 bg-primary/20 rounded-full blur-[100px]" />
          <div className="absolute right-20 top-20 opacity-10">
            <Tag className="w-40 h-40 rotate-12" />
          </div>
        </section>
      </main>

      {/* Footer (Simplified) */}
      <footer className="py-20 border-t mt-20">
        <div className="container mx-auto px-4 text-center">
          <Link href="/" className="flex items-center justify-center gap-2 font-bold text-xl mb-6">
            <ShieldCheck className="h-6 w-6 text-primary" />
            <span className="italic font-serif">CAPS Tutoring</span>
          </Link>
          <p className="text-sm text-black/40 italic mb-8">Professional. Academic. Dedicated.</p>
          <div className="flex justify-center gap-8 text-sm font-medium text-black/60 mb-12">
            <Link href="/subjects" className="hover:text-primary transition-colors">
              Subjects
            </Link>
            <Link href="/pricing" className="hover:text-primary transition-colors">
              Pricing
            </Link>
            <Link href="/booking" className="hover:text-primary transition-colors">
              Book Now
            </Link>
          </div>
          <p className="text-xs text-black/20">© 2026 CAPS Tutoring. Registered in South Africa.</p>
        </div>
      </footer>
    </div>
  )
}
