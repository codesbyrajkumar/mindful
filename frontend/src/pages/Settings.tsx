import { useEffect, useState } from "react"
import { ShieldCheck } from "lucide-react"
import {
    Card,
    ErrorBox,
    Loading,
    PageTitle,
} from "../components/UI"
import { api, errorMessage, humanize } from "../lib/api"

export default function Settings() {
    const [settings, setSettings] = useState<Record<string, unknown> | null>(
        null,
    )
    const [error, setError] = useState("")

    useEffect(() => {
        api.settings()
            .then(setSettings)
            .catch((error) => setError(errorMessage(error)))
    }, [])

    if (error) return <ErrorBox message={error} />
    if (!settings) return <Loading />

    return (
        <>
            <PageTitle
                title="System Settings"
                description="Inspect provider configuration and workflow resource limits."
            />

            <Card className="mb-5">
                <div className="flex items-center gap-3">
                    <ShieldCheck size={25} className="text-teal-400" />

                    <div>
                        <h2 className="font-semibold">Backend Configuration</h2>

                        <p className="mt-1 text-sm text-slate-400">
                            Read-only configuration. API credentials remain on the server.
                        </p>
                    </div>
                </div>
            </Card>

            <div className="grid gap-4 md:grid-cols-2">
                {Object.entries(settings).map(([key, value]) => (
                    <Card key={key}>
                        <h3 className="mb-4 font-semibold capitalize">
                            {humanize(key)}
                        </h3>

                        {typeof value === "object" ? (
                            <pre className="overflow-auto rounded-lg bg-slate-950 p-4 text-xs text-slate-300">
                                {JSON.stringify(value, null, 2)}
                            </pre>
                        ) : (
                            <p className="text-sm text-teal-400">
                                {String(value)}
                            </p>
                        )}
                    </Card>
                ))}
            </div>
        </>
    )
}