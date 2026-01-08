import { TutoringNav } from "../components/tutoring-nav"
import { Button } from "../components/ui/button"
import { CheckCircle2, ShieldCheck, HelpCircle } from "lucide-react"
import Link from "next/link"

export default function PricingPage() {
  return (
    <div className="min-h-screen bg-white">
      <TutoringNav />

      <section className="py-20 text-center">
        <div className="container mx-auto px-4">
          <h1 className="text-4xl md:text-5xl font-bold mb-6">Simple Investment in Success</h1>
          <p className="text-xl text-black/60 italic">No hidden fees. Just results.</p>
        </div>
      </section>

      <section className="py-24">
        <div className="container mx-auto px-4 max-w-5xl">
          <div className="grid md:grid-cols-2 gap-8 items-stretch">
            {/* Group Classes */}
            <div className="flex flex-col p-10 rounded-[2.5rem] border border-slate-200 bg-white">
              <h2 className="text-2xl font-bold mb-2">Group Classes</h2>
              <p className="text-black/60 mb-8">Small cohorts for collaborative learning</p>

              <div className="mb-10">
                <div className="flex items-baseline gap-1">
                  <span className="text-5xl font-bold italic">R500</span>
                  <span className="text-black/60 font-medium">/ month</span>
                </div>
                <p className="text-xs text-black/40 mt-2 font-medium uppercase tracking-wider">Per Subject</p>
              </div>

              <div className="space-y-4 mb-10 flex-grow">
                {[
                  "Weekly 90-minute live sessions",
                  "Access to all lesson recordings",
                  "Weekly marked practice worksheets",
                  "Monthly parent progress reports",
                  "Group WhatsApp Q&A support",
                  "Max 10 learners per group",
                ].map((item, i) => (
                  <div key={i} className="flex items-start gap-3">
                    <CheckCircle2 className="w-5 h-5 text-primary shrink-0 mt-0.5" />
                    <span className="text-black/80">{item}</span>
                  </div>
                ))}
              </div>

              <Button size="lg" className="w-full h-14 rounded-full text-lg" asChild>
                <Link href="/booking?type=group">Book Group Class</Link>
              </Button>
            </div>

            {/* One-on-One */}
            <div className="flex flex-col p-10 rounded-[2.5rem] bg-black text-white">
              <div className="flex justify-between items-start mb-2">
                <h2 className="text-2xl font-bold">One-on-One</h2>
                <div className="bg-primary px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-wider">
                  High Impact
                </div>
              </div>
              <p className="text-white/60 mb-8">100% personalized focus on your goals</p>

              <div className="mb-10">
                <div className="flex items-baseline gap-1">
                  <span className="text-5xl font-bold italic">R200</span>
                  <span className="text-white/60 font-medium">/ hour</span>
                </div>
                <p className="text-xs text-white/40 mt-2 font-medium uppercase tracking-wider">Pay as you go</p>
              </div>

              <div className="space-y-4 mb-10 flex-grow">
                {[
                  "Tailored study plan for your pace",
                  "Direct 1:1 interaction with tutor",
                  "Intensive exam technique mastery",
                  "Flexible scheduling",
                  "Immediate feedback on weak areas",
                  "Personalized assessment marking",
                ].map((item, i) => (
                  <div key={i} className="flex items-start gap-3">
                    <CheckCircle2 className="w-5 h-5 text-primary shrink-0 mt-0.5" />
                    <span className="text-white/80">{item}</span>
                  </div>
                ))}
              </div>

              <Button
                size="lg"
                className="w-full h-14 rounded-full text-lg bg-primary hover:bg-green-600 border-none text-white font-bold"
                asChild
              >
                <Link href="/booking?type=private">Book 1-on-1 Session</Link>
              </Button>
            </div>
          </div>

          <div className="mt-20 grid md:grid-cols-3 gap-8 text-center">
            <div className="space-y-3">
              <div className="w-12 h-12 rounded-full bg-slate-50 flex items-center justify-center mx-auto mb-4">
                <ShieldCheck className="w-6 h-6 text-primary" />
              </div>
              <h4 className="font-bold">Trusted Quality</h4>
              <p className="text-sm text-black/60">Professional tutors focused on CAPS excellence.</p>
            </div>
            <div className="space-y-3">
              <div className="w-12 h-12 rounded-full bg-slate-50 flex items-center justify-center mx-auto mb-4">
                <HelpCircle className="w-6 h-6 text-primary" />
              </div>
              <h4 className="font-bold">Flexible Commitment</h4>
              <p className="text-sm text-black/60">Monthly subscriptions or hourly sessions. No long contracts.</p>
            </div>
            <div className="space-y-3">
              <div className="w-12 h-12 rounded-full bg-slate-50 flex items-center justify-center mx-auto mb-4">
                <CheckCircle2 className="w-6 h-6 text-primary" />
              </div>
              <h4 className="font-bold">Real Results</h4>
              <p className="text-sm text-black/60">Designed to improve confidence and final NSC marks.</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}
