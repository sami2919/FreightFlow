"use client";

import { usePathname } from "next/navigation";
import Link from "next/link";

export function ActiveLink({
  href,
  children,
}: {
  href: string;
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const isActive = href === "/" ? pathname === "/" : pathname.startsWith(href);

  return (
    <Link
      href={href}
      className={`text-sm transition-colors-fast ${
        isActive
          ? "text-[#FAFAFA] font-medium"
          : "text-[#A1A1AA] hover:text-[#FAFAFA]"
      }`}
    >
      {children}
    </Link>
  );
}
