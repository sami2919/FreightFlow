export function EmptyState({
  title,
  description,
  icon,
}: {
  title: string;
  description: string;
  icon?: string;
}) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      {icon && <span className="text-4xl mb-4 text-[#A1A1AA]">{icon}</span>}
      <h3 className="text-lg font-medium text-[#FAFAFA] mb-1">{title}</h3>
      <p className="text-sm text-[#A1A1AA] max-w-md">{description}</p>
    </div>
  );
}
