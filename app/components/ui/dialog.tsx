"use client"

import * as React from "react"
import { cn } from "@/app/components/lib/utils"

interface DialogProps {
  open: boolean
  onOpenChange?: (open: boolean) => void
  children: React.ReactNode
}

export function Dialog({ open, onOpenChange, children }: DialogProps) {
  if (!open) return null

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center"
      onClick={() => onOpenChange?.(false)}
    >
      <div
        className="absolute inset-0 bg-black/50"
        aria-hidden
      />
      <div
        className="relative z-10"
        onClick={(e) => e.stopPropagation()}
      >
        {children}
      </div>
    </div>
  )
}

interface DialogContentProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode
}

export function DialogContent({ 
  className, 
  children,
  ...props 
}: DialogContentProps) {
  return (
    <div
      className={cn(
        "w-full max-w-lg rounded-xl bg-white p-6 shadow-xl",
        className
      )}
      {...props}
    >
      {children}
    </div>
  )
}

export function DialogHeader({ children }: { children: React.ReactNode }) {
  return <div className="mb-4">{children}</div>
}

interface DialogTitleProps extends React.HTMLAttributes<HTMLHeadingElement> {
  children: React.ReactNode
}

export function DialogTitle({ 
  children, 
  className,
  ...props 
}: DialogTitleProps) {
  return (
    <h2 
      className={cn("text-xl font-bold", className)}
      {...props}
    >
      {children}
    </h2>
  )
}