import { repositoryUrl } from "./example-data";
import { Icon } from "./icons";

export function Repository({ className }: { className: string }) {
  if (!repositoryUrl) {
    return <span className={className} title="The repository is not yet public">GitHub soon</span>;
  }
  return (
    <a className={className} href={repositoryUrl} target="_blank" rel="noopener noreferrer" aria-label="GitHub (opens in new tab)">
      GitHub <Icon name="arrow-up-right" className="h-[18px] w-[18px]" />
    </a>
  );
}
