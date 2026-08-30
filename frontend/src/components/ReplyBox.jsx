export default function ReplyBox({ reply, onCopy }) {
  return <div className="reply-block"><div className="reply-heading"><span>Suggested reply</span><span className="reply-badge">READY TO EDIT</span></div><p>{reply}</p>{onCopy && <button className="text-button" onClick={() => navigator.clipboard.writeText(reply)}>Copy reply</button>}</div>
}
