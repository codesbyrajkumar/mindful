import { useEffect, useState } from "react"
import { NavLink, Outlet } from "react-router-dom"
import {
    Activity,
    Bot,
    BrainCircuit,
    Database,
    FileText,
    Files,
    History,
    LayoutDashboard,
    Menu,
    MessageSquare,
    Search,
    Settings,
    X,
} from "lucide-react"
import { api } from "../lib/api"

const links = [
    { path: "/", name: "Overview", icon: LayoutDashboard },
    { path: "/assistant", name: "AI Assistant", icon: MessageSquare },
    { path: "/agents", name: "Agent Playground", icon: Bot },
    { path: "/documents", name: "Documents", icon: Files },
    { path: "/search", name: "Search Explorer", icon: Search },
    { path: "/sql", name: "SQL Intelligence", icon: Database },
    { path: "/reports", name: "Reports", icon: FileText },
    { path: "/analytics", name: "Analytics", icon: Activity },
    { path: "/history", name: "Execution History", icon: History },
    { path: "/settings", name: "Settings", icon: Settings },
]

export default function Layout() {
    const [open, setOpen] = useState(false)
    const [online, setOnline] = useState<boolean | null>(null)

    useEffect(() => {
        let active = true

        async function check() {
            try {
                await api.health()
                if (active) setOnline(true)
            } catch {
                if (active) setOnline(false)
            }
        }

        void check()

        const timer = window.setInterval(check, 30000)

        return () => {
            active = false
            window.clearInterval(timer)
        }
    }, [])

    return (
        <div className="min-h-screen">
            {open && (
                <button
                    aria-label="Close navigation"
                    onClick={() => setOpen(false)}
                    className="fixed inset-0 z-30 bg-black/60 lg:hidden"
                />
            )}

            <aside
                className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-slate-800 bg-slate-950 transition-transform lg:translate-x-0 ${open ? "translate-x-0" : "-translate-x-full"
                    }`}
            >
                <div className="flex items-center gap-3 p-6">
                    <div className="rounded-xl bg-teal-600 p-2.5">
                        <BrainCircuit size={26} />
                    </div>

                    <div>
                        <h1 className="text-xl font-bold">Mindful</h1>
                        <p className="text-xs text-slate-500">
                            Enterprise Intelligence
                        </p>
                    </div>

                    <button
                        aria-label="Close sidebar"
                        onClick={() => setOpen(false)}
                        className="ml-auto lg:hidden"
                    >
                        <X size={18} />
                    </button>
                </div>

                <p className="px-6 py-4 text-xs font-semibold tracking-widest text-slate-500">
                    WORKSPACE
                </p>

                <nav className="flex-1 space-y-1 overflow-auto px-3">
                    {links.map((link) => {
                        const Icon = link.icon

                        return (
                            <NavLink
                                key={link.path}
                                to={link.path}
                                end={link.path === "/"}
                                onClick={() => setOpen(false)}
                                className={({ isActive }) =>
                                    `flex items-center gap-3 rounded-lg px-3 py-3 text-sm transition ${isActive
                                        ? "bg-teal-500/10 text-teal-400"
                                        : "text-slate-400 hover:bg-slate-900 hover:text-white"
                                    }`
                                }
                            >
                                <Icon size={18} />
                                {link.name}
                            </NavLink>
                        )
                    })}
                </nav>

                <div className="border-t border-slate-800 p-5 text-xs text-slate-500">
                    <p>Mindful v0.1.0</p>
                    <p className="mt-2">Local intelligence workspace</p>
                </div>
            </aside>

            <div className="lg:ml-64">
                <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-slate-800 bg-slate-950 px-5">
                    <div className="flex items-center gap-3">
                        <button
                            aria-label="Open sidebar"
                            onClick={() => setOpen(true)}
                            className="lg:hidden"
                        >
                            <Menu size={22} />
                        </button>

                        <p className="text-sm text-slate-400">
                            Intelligence Workspace
                        </p>
                    </div>

                    <div className="flex items-center gap-4">
                        <div className="flex items-center gap-2 text-xs">
                            <span
                                className={`size-2 rounded-full ${online === null
                                        ? "bg-slate-500"
                                        : online
                                            ? "bg-emerald-400"
                                            : "bg-red-400"
                                    }`}
                            />

                            {online === null
                                ? "Connecting"
                                : online
                                    ? "API Online"
                                    : "API Offline"}
                        </div>

                        <div className="flex size-9 items-center justify-center rounded-full bg-slate-800 text-xs font-semibold">
                            RK
                        </div>
                    </div>
                </header>

                <main className="mx-auto max-w-[1600px] p-4 md:p-7">
                    <Outlet />
                </main>
            </div>
        </div>
    )
}