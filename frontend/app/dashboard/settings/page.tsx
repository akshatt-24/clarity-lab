import { FileLock2, Trash2, UserRound } from "lucide-react";
import DashboardLayout from "@/components/layout/DashboardLayout";

const items = [
  {
    title: "Account",
    body: "Sign-in is handled by Clerk. Use the avatar menu in the top-right corner to manage your profile or sign out.",
    icon: UserRound,
  },
  {
    title: "What is stored",
    body: "Your PDF is deleted right after it is read. Only the extracted test names, values, reference ranges and explanations are saved, and only you can see them.",
    icon: FileLock2,
  },
  {
    title: "Your data",
    body: "Delete any report from the Reports page and its results are removed permanently. Only test names, values and ranges are sent to the AI provider, never the document itself.",
    icon: Trash2,
  },
];

export default function SettingsPage() {
  return (
    <DashboardLayout>
      <div className="mx-auto max-w-[1100px]">
        <h1 className="text-2xl font-semibold tracking-tight text-[#0e1d38]">Settings</h1>
        <p className="mt-1.5 text-sm text-[#5a6b86]">Account and privacy</p>
        <div className="mt-7 grid gap-4 md:grid-cols-2">
          {items.map((item) => (
            <article key={item.title} className="glass-card rounded-2xl p-6">
              <div className="grid h-11 w-11 place-items-center rounded-xl bg-[#edf3f8] text-[#1f8068]">
                <item.icon size={22} strokeWidth={1.9} />
              </div>
              <h2 className="mt-5 text-sm font-semibold text-[#0e1d38]">{item.title}</h2>
              <p className="mt-2 text-sm leading-relaxed text-[#5a6b86]">{item.body}</p>
            </article>
          ))}
        </div>
        <p className="mt-6 text-xs text-[#8a97aa]">
          ClarityLab is an educational project. It does not provide medical advice, diagnosis or treatment.
        </p>
      </div>
    </DashboardLayout>
  );
}
