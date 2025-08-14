import * as React from "react";
import { createRoot } from "react-dom/client";
import { v4 as uuidv4 } from "uuid";

import "./app.css";

const root = createRoot(document.body);
root.render(<App id="app" />);

import {
  Background,
  Controls,
  Handle,
  MiniMap,
  ReactFlow,
  addEdge,
  applyEdgeChanges,
  applyNodeChanges,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { useCallback, useState } from "react";

function DocNode({ id, data }) {
  let displayText = data.text;
  if (typeof displayText === "string" && displayText.length > 12) {
    displayText = displayText.slice(0, 10) + "...";
  }
  return (
    <div className="docnode">
      <b>{data.title}</b>
      <p>{displayText}</p>
      <button onClick={() => data.deleteNode(id)}>Delete</button>
      <Handle position="top" type="target" />
      <Handle position="bottom" type="source" />
    </div>
  );
}
const nodeTypes = {
  doc: DocNode,
};

const initialNodes = [
  {
    id: "n1",
    position: { x: 0, y: 0 },
    type: "doc",
    data: {
      title: "Node 1",
      text: "Click on Node to edit. Or click on background to create new",
    },
  },
  {
    id: "n2",
    position: { x: 0, y: 100 },
    type: "doc",
    data: {
      title: "Node 2",
      text: "drag between nodes to add edge (from source's bottom to target's top)",
    },
  },
];
const initialEdges = [{ id: "n1-n2", source: "n1", target: "n2" }];

export default function App() {
  // Delete node and remove connected edges
  const deleteNode = useCallback((nodeId) => {
    setNodes((nds) => nds.filter((n) => n.id !== nodeId));
    setEdges((eds) =>
      eds.filter((e) => e.source !== nodeId && e.target !== nodeId)
    );
  }, []);
  const [nodes, setNodes] = useState(initialNodes);
  const [edges, setEdges] = useState(initialEdges);
  const [selectedNodeId, setSelectedNodeId] = useState(null);
  const [createForm, setCreateForm] = useState({ title: "", text: "" });
  const onNodesChange = useCallback(
    (changes) =>
      setNodes((nodesSnapshot) => applyNodeChanges(changes, nodesSnapshot)),
    []
  );
  const onEdgesChange = useCallback(
    (changes) =>
      setEdges((edgesSnapshot) => applyEdgeChanges(changes, edgesSnapshot)),
    []
  );
  const onConnect = useCallback(
    (params) => setEdges((edgesSnapshot) => addEdge(params, edgesSnapshot)),
    []
  );

  const handleCreate = (event) => {
    event.preventDefault();
    if (createForm && createForm.title) {
      const node = {
        id: uuidv4(),
        type: "doc",
        position: { x: 10, y: 10 },
        data: { title: createForm.title, text: createForm.text },
      };
      setNodes([...nodes, node]);
      setCreateForm({ title: "", text: "" });
    }
  };

  // Inject deleteNode into each node's data (all nodes are doc nodes)
  const nodesWithDelete = nodes.map((node) => ({
    ...node,
    data: { ...node.data, deleteNode },
  }));

  // Find the selected node
  const selectedNode = nodes.find((n) => n.id === selectedNodeId);

  return (
    <div className="app-container">
      {/* Ping Test Button 
      <div style={{ position: 'absolute', top: 10, right: 10, zIndex: 1000 }}>
        <button
          onClick={async () => {
            try {
              const res = await fetch('http://localhost:5000/ping');
              const data = await res.json();
              alert('Backend says: ' + data.message);
            } catch (err) {
              alert('Ping failed: ' + err.message);
            }
          }}
        >
          Test Backend Ping
        </button>
      </div>
      */}

      <div style={{ width: "80%", height: "100%" }}>
        <ReactFlow
          nodes={nodesWithDelete}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          fitView
          nodeTypes={nodeTypes}
          onNodeClick={(_, node) => setSelectedNodeId(node.id)}
          onPaneClick={() => setSelectedNodeId(null)}
        >
          <Controls />
          <MiniMap />
          <Background variant="dots" gap={12} size={1} />
        </ReactFlow>
      </div>

      <div
        className="sidebar-editor"
        style={{
          width: "20%",
          height: "100%",
          borderStyle: "solid",
          padding: "1rem",
        }}
      >
        <b>{selectedNode ? "Node Editor" : "Create Node"}</b>
        {selectedNode ? (
          <form>
            <label htmlFor="edit-title">Title</label>
            <input
              type="text"
              id="edit-title"
              value={selectedNode.data.title}
              onChange={(e) => {
                const newTitle = e.target.value;
                setNodes((nodes) =>
                  nodes.map((n) =>
                    n.id === selectedNodeId
                      ? { ...n, data: { ...n.data, title: newTitle } }
                      : n
                  )
                );
              }}
            />
            <br />
            <label htmlFor="edit-text">Text</label>
            <textarea
              id="edit-text"
              value={selectedNode.data.text}
              onChange={(e) => {
                const newText = e.target.value;
                setNodes((nodes) =>
                  nodes.map((n) =>
                    n.id === selectedNodeId
                      ? { ...n, data: { ...n.data, text: newText } }
                      : n
                  )
                );
              }}
            />
          </form>
        ) : (
          <form onSubmit={handleCreate}>
            <input type="submit" value="Add Node" /> <br />
            <label htmlFor="create-title">Title</label>
            <input
              type="text"
              id="create-title"
              value={createForm.title}
              onChange={(e) =>
                setCreateForm((f) => ({ ...f, title: e.target.value }))
              }
            />
            <br />
            <label htmlFor="create-text">Text</label>
            <textarea
              id="create-text"
              value={createForm.text}
              onChange={(e) =>
                setCreateForm((f) => ({ ...f, text: e.target.value }))
              }
            />
            <br />
            <label htmlFor="create-doc">Create from Document (PDF)</label>
            <input
              type="file"
              id="create-doc"
              accept="application/pdf"
              onChange={async (e) => {
                const file = e.target.files[0];

                if (!file) return;
                // Upload PDF to backend and extract text
                const formData = new FormData();
                formData.append("file", file);
                formData.append(
                  "process",
                  createForm.title || "Extract from PDF"
                );
                try {
                  const res = await fetch("http://localhost:5000/extract", {
                    method: "POST",
                    body: formData,
                  });
                  const contentType = res.headers.get("content-type");
                  if (contentType && contentType.includes("application/json")) {
                    const result = await res.json();
                    if (result.description_of_steps) {
                      setCreateForm((f) => ({
                        ...f,
                        text: result.description_of_steps.join("\n"),
                      }));
                    } else if (result.error) {
                      setCreateForm((f) => ({
                        ...f,
                        text: "Error: " + result.error,
                      }));
                    } else {
                      setCreateForm((f) => ({
                        ...f,
                        text: JSON.stringify(result),
                      }));
                    }
                  } else {
                    const text = await res.text();
                    setCreateForm((f) => ({
                      ...f,
                      text: "Error: Unexpected response: " + text,
                    }));
                  }
                } catch (err) {
                  setCreateForm((f) => ({
                    ...f,
                    text: "Error: " + err.message,
                  }));
                }
              }}
            />
            <br />
          </form>
        )}
      </div>
    </div>
  );
}
