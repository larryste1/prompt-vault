# Build stage
FROM golang:1.21-alpine AS builder

WORKDIR /app

# Install git for fetching dependencies
RUN apk add --no-cache git

# Copy go mod files
COPY go/go.mod go/go.sum ./
RUN go mod download

# Copy source
COPY go/ .

# Build
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o vault ./main.go

# Final stage
FROM alpine:latest

WORKDIR /app

# Install ca-certificates for HTTPS
RUN apk --no-cache add ca-certificates

# Copy binary
COPY --from=builder /app/vault .

# Create data directory
RUN mkdir -p /app/data

# Set environment
ENV PROMPT_VAULT_DATA=/app/data

ENTRYPOINT ["./vault"]
CMD ["--help"]
