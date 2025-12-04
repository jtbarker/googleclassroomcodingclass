import { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

const API_URL = 'http://localhost:5000/todos';

function App() {
  const [todos, setTodos] = useState([])
  const [newTodo, setNewTodo] = useState('')

  useEffect(() => {
    fetchTodos();
  }, [])

  const fetchTodos = async () => {
    try {
      const response = await axios.get(API_URL);
      setTodos(response.data);
    } catch (error) {
      console.error('Error fetching todos:', error);
    }
  }

  const addTodo = async (e) => {
    e.preventDefault();
    if (!newTodo.trim()) return;

    try {
      const response = await axios.post(API_URL, { text: newTodo });
      setTodos([...todos, response.data]);
      setNewTodo('');
    } catch (error) {
      console.error('Error adding todo:', error);
    }
  }

  const toggleComplete = async (todo) => {
    try {
      const response = await axios.put(`${API_URL}/${todo.id}`, {
        completed: !todo.completed
      });
      setTodos(todos.map(t => t.id === todo.id ? response.data : t));
    } catch (error) {
      console.error('Error updating todo:', error);
    }
  }

  const deleteTodo = async (id) => {
    try {
      await axios.delete(`${API_URL}/${id}`);
      setTodos(todos.filter(t => t.id !== id));
    } catch (error) {
      console.error('Error deleting todo:', error);
    }
  }

  const moveTodo = async (index, direction) => {
    const newTodos = [...todos];
    if (direction === 'up') {
      if (index === 0) return;
      [newTodos[index], newTodos[index - 1]] = [newTodos[index - 1], newTodos[index]];
    } else {
      if (index === newTodos.length - 1) return;
      [newTodos[index], newTodos[index + 1]] = [newTodos[index + 1], newTodos[index]];
    }

    setTodos(newTodos); // Optimistic update

    // Send new order to backend
    try {
      await axios.post(`${API_URL}/reorder`, {
        order: newTodos.map(t => t.id)
      });
    } catch (error) {
      console.error('Error reordering todos:', error);
      fetchTodos(); // Revert on error
    }
  }

  return (
    <div className="container">
      <h1>Priority Todo List</h1>

      <form onSubmit={addTodo} className="add-todo-form">
        <input
          type="text"
          value={newTodo}
          onChange={(e) => setNewTodo(e.target.value)}
          placeholder="What needs to be done?"
        />
        <button type="submit">Add</button>
      </form>

      <div className="todo-list">
        {todos.map((todo, index) => (
          <div key={todo.id} className={`todo-item ${todo.completed ? 'completed' : ''}`}>
             <div className="todo-content">
               <input
                 type="checkbox"
                 checked={todo.completed}
                 onChange={() => toggleComplete(todo)}
               />
               <span>{todo.text}</span>
             </div>
             <div className="todo-actions">
               <button onClick={() => moveTodo(index, 'up')} disabled={index === 0}>↑</button>
               <button onClick={() => moveTodo(index, 'down')} disabled={index === todos.length - 1}>↓</button>
               <button onClick={() => deleteTodo(todo.id)} className="delete-btn">×</button>
             </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default App
