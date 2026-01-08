"use client"

import * as React from "react"
import { Card, CardContent, CardHeader, CardTitle } from "../../components/ui/card"
import { Button } from "../../components/ui/button"
import { Input } from "../../components/ui/input"
import { Label } from "../../components/ui/label"
import { Users, Globe, Search, ArrowRight, ArrowLeft, ShieldCheck } from "lucide-react"
import { AnalysisCard } from "../../components/analysis-card"
import { FinalAnalysis } from "../../components/final-analysis"
import { Suspense } from "react"

export default function AnalysisToolPage() {
  const [step, setStep] = React.useState(1)

  return (
    <Suspense fallback={null}>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Brand Positioning Analyst</h1>
            <p className="text-muted-foreground">Follow the steps below to validate brand alignment.</p>
          </div>
          <div className="flex items-center gap-2 px-3 py-1 bg-accent rounded-full text-xs font-medium">
            Step {step} of 4
            <div className="w-24 h-1.5 bg-background rounded-full overflow-hidden ml-2">
              <div
                className="h-full bg-primary transition-all duration-300"
                style={{ width: `${(step / 4) * 100}%` }}
              />
            </div>
          </div>
        </div>

        {step === 1 && (
          <div className="animate-in fade-in slide-in-from-right-4 duration-500">
            <Card>
              <CardHeader>
                <Users className="size-8 text-primary mb-2" />
                <CardTitle>Define Audience</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>Target Audience / Segment</Label>
                  <Input
                    placeholder="e.g., Grade 10-12 CAPS Learners"
                    defaultValue="Grade 10-12 Learners (South Africa CAPS)"
                  />
                  <p className="text-xs text-muted-foreground">
                    Specifying the curriculum helps focus the validation criteria.
                  </p>
                </div>
                <Button onClick={() => setStep(2)} className="w-full">
                  Next Step <ArrowRight className="ml-2 size-4" />
                </Button>
              </CardContent>
            </Card>
          </div>
        )}

        {step === 2 && (
          <div className="animate-in fade-in slide-in-from-right-4 duration-500 space-y-4">
            <Card>
              <CardHeader>
                <Globe className="size-8 text-primary mb-2" />
                <CardTitle>Input Competitors</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid gap-4 sm:grid-cols-2">
                  <div className="space-y-2">
                    <Label>Brand Name</Label>
                    <Input placeholder="e.g., The Answer Series" />
                  </div>
                  <div className="space-y-2">
                    <Label>Website URL</Label>
                    <Input placeholder="https://..." />
                  </div>
                </div>
                <Button variant="outline" className="w-full bg-transparent">
                  Add Another Competitor
                </Button>
                <div className="flex gap-3">
                  <Button variant="ghost" onClick={() => setStep(1)}>
                    <ArrowLeft className="mr-2 size-4" /> Back
                  </Button>
                  <Button onClick={() => setStep(3)} className="flex-1">
                    Analyze Now <Search className="ml-2 size-4" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {step === 3 && (
          <div className="animate-in fade-in zoom-in-95 duration-500 space-y-6">
            <div className="grid gap-6">
              <AnalysisCard
                brand="The Answer Series"
                link="https://www.theanswerseries.co.za"
                mention="Specifically designed for Grade 10, 11 and 12 learners following the CAPS curriculum in South Africa."
                location="H1 Header & Meta Description"
                score={9}
                reasoning="Strong alignment with CAPS curriculum and specific grade targeting. Clearly mentions South African context."
              />
              <AnalysisCard
                brand="Siyavula Education"
                link="https://www.siyavula.com"
                mention="Open textbooks for Grade 10-12 Mathematics and Physical Sciences mapped to the South African CAPS curriculum."
                location="URL Path /grade-10-12-caps"
                score={8}
                reasoning="Good curriculum alignment and grade specificity. Could be more explicit about target audience benefits."
              />
            </div>
            <div className="flex justify-end gap-3">
              <Button variant="ghost" onClick={() => setStep(2)}>
                <ArrowLeft className="mr-2 size-4" /> Back
              </Button>
              <Button onClick={() => setStep(4)}>
                Finalize Results <ShieldCheck className="ml-2 size-4" />
              </Button>
            </div>
          </div>
        )}

        {step === 4 && (
          <div className="animate-in fade-in slide-in-from-bottom-4 duration-500 space-y-8">
            <FinalAnalysis 
              status="Validated"
              summary="Both competitors show strong alignment with the target audience of Grade 10-12 CAPS learners in South Africa. The Answer Series demonstrates excellent positioning with explicit curriculum references."
              conclusion="Your brand positioning is validated against competitors. Consider emphasizing specific grade-level benefits to match The Answer Series' clarity."
            />
            <div className="flex justify-center">
              <Button size="lg" onClick={() => setStep(1)} variant="outline">
                Start New Analysis
              </Button>
            </div>
          </div>
        )}
      </div>
    </Suspense>
  )
}