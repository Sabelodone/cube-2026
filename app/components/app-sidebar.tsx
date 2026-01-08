"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { LayoutDashboard, Search, BookOpen, Settings, History, ShieldCheck, ChevronRight } from "lucide-react"

import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarGroup,
  SidebarMenuButton,
  SidebarProvider,
  SidebarRail,
  SidebarGroupLabel,
  SidebarSeparator,
} from "./ui/sidebar"
import { cn } from "./lib/utils"

const navItems = [
  {
    title: "Overview",
    url: "/dashboard",
    icon: LayoutDashboard,
  },
  {
    title: "Brand Analysis",
    url: "/dashboard/analysis",
    icon: Search,
  },
  {
    title: "History",
    url: "/dashboard/history",
    icon: History,
  },
  {
    title: "Resources",
    url: "/dashboard/resources",
    icon: BookOpen,
  },
  {
    title: "Settings",
    url: "/dashboard/settings",
    icon: Settings,
  },
]

export function AppSidebar() {
  const pathname = usePathname()

  return (
    <SidebarProvider>
      <Sidebar collapsible="icon">
        <SidebarHeader className="h-14 border-b px-6 flex items-center justify-between">
          <div className="flex items-center gap-2 font-semibold">
            <div className="size-6 rounded bg-primary flex items-center justify-center text-primary-foreground">
              <ShieldCheck className="size-4" />
            </div>
            <span className="group-data-[collapsible=icon]:hidden">Validator AI</span>
          </div>
        </SidebarHeader>
        <SidebarContent className="px-3 py-4">
          <SidebarGroup>
            {navItems.map((item) => (
              <SidebarMenuButton
                key={item.title}
                asChild
                isActive={pathname === item.url}
                tooltip={item.title}
                className={cn(
                  "h-10 transition-colors",
                  pathname === item.url ? "bg-primary/10 text-primary hover:bg-primary/15" : "hover:bg-accent",
                )}
              >
                <Link href={item.url}>
                  <item.icon className="size-5" />
                  <span>{item.title}</span>
                </Link>
              </SidebarMenuButton>
            ))}
          </SidebarGroup>
        </SidebarContent>
        <SidebarFooter className="border-t p-4 group-data-[collapsible=icon]:hidden">
          <div className="flex items-center gap-3 rounded-lg bg-accent/50 p-3">
            <div className="size-8 rounded-full bg-primary/20 flex items-center justify-center text-primary font-bold text-xs">
              JD
            </div>
            <div className="flex flex-col min-w-0 overflow-hidden">
              <span className="text-sm font-medium truncate">John Doe</span>
              <span className="text-xs text-muted-foreground truncate italic">Grade 12 CAPS</span>
            </div>
            <ChevronRight className="ml-auto size-4 text-muted-foreground" />
          </div>
        </SidebarFooter>
        <SidebarRail />
      </Sidebar>
    </SidebarProvider>
  )
}