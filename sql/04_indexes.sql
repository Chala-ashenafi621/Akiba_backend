-- Foreign-key columns are not indexed automatically by PostgreSQL.
CREATE INDEX idx_documents_user_id ON documents (user_id);
CREATE INDEX idx_documents_category_id ON documents (category_id);

-- Supports filtering published/draft/archived documents and status reports.
CREATE INDEX idx_documents_status ON documents (status);

-- Supports the tag-to-document direction of the many-to-many lookup.
-- The document_tags primary key already indexes (document_id, tag_id).
CREATE INDEX idx_document_tags_tag_id ON document_tags (tag_id);

-- Supports newest-first document listings and recent-document queries.
CREATE INDEX idx_documents_created_at ON documents (created_at DESC);
CREATE INDEX idx_documents_updated_at ON documents (updated_at DESC);
