interface Props {
  color: string;
  text: string;
}

export function WfLabel({ color, text }: Props) {
  return (
    <div className="wf-label">
      <span className="wf-label-dot" style={{ background: `var(--${color})` }} aria-hidden="true" />
      {text}
    </div>
  );
}
