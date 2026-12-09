// TodoList component
import type { Todo } from '../api'

interface TodoListProps {
  todos: Todo[]
}

const kindLabels: Record<string, string> = {
  TODO: 'TODO',
  FIXME: 'FIXME',
  HACK: 'HACK',
  XXX: 'XXX',
  BUG: 'BUG',
  NOTE: 'NOTE',
  OPTIMIZE: 'OPTIMIZE',
  REVIEW: 'REVIEW',
}

const kindClasses: Record<string, string> = {
  TODO: 'todo-kind-todo',
  FIXME: 'todo-kind-fixme',
  HACK: 'todo-kind-hack',
  XXX: 'todo-kind-xxx',
  BUG: 'todo-kind-fixme',
  NOTE: 'todo-kind-todo',
  OPTIMIZE: 'todo-kind-todo',
  REVIEW: 'todo-kind-todo',
}

export function TodoList({ todos }: TodoListProps) {
  if (!todos.length) {
    return (
      <div className="empty-state">
        <svg className="empty-state-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
          <path d="M9 11l3 3L22 4" />
          <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11" />
        </svg>
        <p>No TODOs found</p>
      </div>
    )
  }

  // Group by file
  const grouped = todos.reduce((acc, todo) => {
    if (!acc[todo.file]) acc[todo.file] = []
    acc[todo.file].push(todo)
    return acc
  }, {} as Record<string, Todo[]>)

  return (
    <div>
      {Object.entries(grouped).map(([file, fileTodos]) => (
        <div key={file} className="todo-group">
          <div className="todo-file">{file}</div>
          <ul className="todo-list" role="list">
            {fileTodos.map(todo => (
              <li key={todo.id} className="todo-item">
                <span className={`todo-kind ${kindClasses[todo.kind] || 'todo-kind-todo'}`}>
                  {kindLabels[todo.kind] || todo.kind}
                </span>
                <span className="todo-text">{todo.text}</span>
                <span className="todo-location">{todo.file}:{todo.line}</span>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  )
}