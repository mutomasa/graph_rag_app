-- Graph RAG Application サンプルデータ
-- Neo4jに投入するサンプルデータのCypherクエリ

-- 既存データをクリア
MATCH (n) DETACH DELETE n;

-- 人物ノードの作成
CREATE (alice:Person {name: 'Alice Johnson', age: 30, occupation: 'Software Engineer', skills: ['Python', 'Neo4j', 'Machine Learning'], department: 'Engineering'})
CREATE (bob:Person {name: 'Bob Smith', age: 28, occupation: 'Data Scientist', skills: ['Python', 'R', 'Statistics'], department: 'Data Science'})
CREATE (charlie:Person {name: 'Charlie Brown', age: 35, occupation: 'Project Manager', skills: ['Agile', 'Scrum', 'Leadership'], department: 'Management'})
CREATE (diana:Person {name: 'Diana Wilson', age: 32, occupation: 'UX Designer', skills: ['Figma', 'User Research', 'Prototyping'], department: 'Design'})
CREATE (edward:Person {name: 'Edward Davis', age: 29, occupation: 'DevOps Engineer', skills: ['Docker', 'Kubernetes', 'AWS'], department: 'Operations'})

-- プロジェクトノードの作成
CREATE (project1:Project {name: 'Graph RAG System', description: 'A retrieval-augmented generation system using graph databases', status: 'In Progress', start_date: '2024-01-15', budget: 50000})
CREATE (project2:Project {name: 'AI Chatbot Platform', description: 'Intelligent chatbot platform with natural language processing', status: 'Planning', start_date: '2024-03-01', budget: 75000})
CREATE (project3:Project {name: 'Data Analytics Dashboard', description: 'Real-time analytics dashboard for business intelligence', status: 'Completed', start_date: '2023-10-01', end_date: '2024-02-28', budget: 30000})

-- 技術ノードの作成
CREATE (tech1:Technology {name: 'Neo4j', category: 'Database', type: 'Graph Database', version: '5.0', description: 'Leading graph database platform'})
CREATE (tech2:Technology {name: 'vLLM', category: 'AI/ML', type: 'Inference Engine', version: '0.2.0', description: 'High-performance LLM inference and serving'})
CREATE (tech3:Technology {name: 'LangChain', category: 'Framework', type: 'LLM Framework', version: '0.1.0', description: 'Framework for developing applications with LLMs'})
CREATE (tech4:Technology {name: 'Streamlit', category: 'Web Framework', type: 'Python Web App', version: '1.28.0', description: 'Fastest way to build data apps'})
CREATE (tech5:Technology {name: 'Python', category: 'Programming Language', type: 'General Purpose', version: '3.11', description: 'High-level programming language'})
CREATE (tech6:Technology {name: 'Docker', category: 'DevOps', type: 'Containerization', version: '24.0', description: 'Container platform for applications'})

-- 会社ノードの作成
CREATE (company1:Company {name: 'TechCorp Inc.', industry: 'Technology', size: 'Medium', founded: 2015, location: 'San Francisco'})
CREATE (company2:Company {name: 'DataFlow Solutions', industry: 'Data Analytics', size: 'Small', founded: 2020, location: 'New York'})
CREATE (company3:Company {name: 'AI Innovations Ltd.', industry: 'Artificial Intelligence', size: 'Large', founded: 2018, location: 'London'})

-- リレーションシップの作成

-- 人物とプロジェクトの関係
CREATE (alice)-[:WORKS_ON {role: 'Lead Developer', start_date: '2024-01-15'}]->(project1)
CREATE (bob)-[:WORKS_ON {role: 'Data Scientist', start_date: '2024-01-15'}]->(project1)
CREATE (charlie)-[:MANAGES {role: 'Project Manager', start_date: '2024-01-15'}]->(project1)
CREATE (diana)-[:WORKS_ON {role: 'UX Designer', start_date: '2024-03-01'}]->(project2)
CREATE (edward)-[:WORKS_ON {role: 'DevOps Engineer', start_date: '2023-10-01'}]->(project3)

-- プロジェクトと技術の関係
CREATE (project1)-[:USES {purpose: 'Primary Database'}]->(tech1)
CREATE (project1)-[:USES {purpose: 'LLM Inference'}]->(tech2)
CREATE (project1)-[:USES {purpose: 'RAG Framework'}]->(tech3)
CREATE (project1)-[:USES {purpose: 'Web Interface'}]->(tech4)
CREATE (project2)-[:USES {purpose: 'Backend Development'}]->(tech5)
CREATE (project2)-[:USES {purpose: 'Containerization'}]->(tech6)
CREATE (project3)-[:USES {purpose: 'Data Processing'}]->(tech5)

-- 人物と技術の関係（スキル）
CREATE (alice)-[:KNOWS {level: 'Expert', years_experience: 5}]->(tech1)
CREATE (alice)-[:KNOWS {level: 'Intermediate', years_experience: 2}]->(tech2)
CREATE (alice)-[:KNOWS {level: 'Advanced', years_experience: 3}]->(tech3)
CREATE (bob)-[:KNOWS {level: 'Expert', years_experience: 4}]->(tech5)
CREATE (bob)-[:KNOWS {level: 'Advanced', years_experience: 3}]->(tech2)
CREATE (edward)-[:KNOWS {level: 'Expert', years_experience: 6}]->(tech6)

-- 人物間の関係
CREATE (alice)-[:COLLABORATES_WITH {project: 'Graph RAG System'}]->(bob)
CREATE (alice)-[:REPORTS_TO {department: 'Engineering'}]->(charlie)
CREATE (bob)-[:COLLABORATES_WITH {project: 'Graph RAG System'}]->(charlie)
CREATE (diana)-[:COLLABORATES_WITH {project: 'AI Chatbot Platform'}]->(edward)

-- 会社との関係
CREATE (alice)-[:EMPLOYED_BY {position: 'Senior Engineer', start_date: '2022-03-01'}]->(company1)
CREATE (bob)-[:EMPLOYED_BY {position: 'Data Scientist', start_date: '2023-01-15'}]->(company1)
CREATE (charlie)-[:EMPLOYED_BY {position: 'Project Manager', start_date: '2021-06-01'}]->(company1)
CREATE (diana)-[:EMPLOYED_BY {position: 'UX Designer', start_date: '2023-08-01'}]->(company2)
CREATE (edward)-[:EMPLOYED_BY {position: 'DevOps Engineer', start_date: '2022-11-01'}]->(company3)

-- 技術間の関係
CREATE (tech1)-[:COMPATIBLE_WITH {version: '5.0+'}]->(tech3)
CREATE (tech2)-[:COMPATIBLE_WITH {version: '0.2.0+'}]->(tech3)
CREATE (tech4)-[:BUILT_WITH {language: 'Python'}]->(tech5)
CREATE (tech6)-[:DEPLOYMENT_PLATFORM_FOR {environment: 'Production'}]->(tech4)

-- ドキュメントノードの作成
CREATE (doc1:Document {title: 'Graph RAG Architecture', content: 'This document describes the architecture of our graph-based RAG system', type: 'Technical Specification', author: 'Alice Johnson', created_date: '2024-01-20'})
CREATE (doc2:Document {title: 'vLLM Integration Guide', content: 'Step-by-step guide for integrating vLLM with our system', type: 'User Guide', author: 'Bob Smith', created_date: '2024-02-01'})
CREATE (doc3:Document {title: 'Project Timeline', content: 'Detailed timeline for the Graph RAG project implementation', type: 'Project Plan', author: 'Charlie Brown', created_date: '2024-01-10'})

-- ドキュメントとの関係
CREATE (doc1)-[:DESCRIBES {aspect: 'Architecture'}]->(project1)
CREATE (doc1)-[:REFERENCES {section: 'Database Design'}]->(tech1)
CREATE (doc2)-[:DESCRIBES {aspect: 'Integration'}]->(tech2)
CREATE (doc2)-[:RELATED_TO {topic: 'LLM Setup'}]->(project1)
CREATE (doc3)-[:PLANS {phase: 'Implementation'}]->(project1)
CREATE (doc3)-[:ASSIGNED_TO {role: 'Project Manager'}]->(charlie);

-- インデックスの作成（パフォーマンス向上のため）
CREATE INDEX person_name_index FOR (p:Person) ON (p.name);
CREATE INDEX project_name_index FOR (p:Project) ON (p.name);
CREATE INDEX technology_name_index FOR (t:Technology) ON (t.name);
CREATE INDEX company_name_index FOR (c:Company) ON (c.name);
CREATE INDEX document_title_index FOR (d:Document) ON (d.title);
