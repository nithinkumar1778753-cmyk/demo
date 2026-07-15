import React, { useState } from 'react'
import { Calendar, User, FileText, MessageSquare } from 'lucide-react'
import { Interaction } from '../features/interactionSlice'

interface StructuredFormProps {
  onSubmit: (data: Partial<Interaction>) => void
}

/**
 * Structured form component for traditional interaction logging.
 * Provides fields for HCP name, date, interaction type, and notes.
 */
const StructuredForm: React.FC<StructuredFormProps> = ({ onSubmit }) => {
  const [formData, setFormData] = useState({
    hcp_name: '',
    specialty: '',
    date: new Date().toISOString().split('T')[0],
    interaction_type: 'meeting',
    notes: '',
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit(formData)
    // Reset form
    setFormData({
      hcp_name: '',
      specialty: '',
      date: new Date().toISOString().split('T')[0],
      interaction_type: 'meeting',
      notes: '',
    })
  }

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>
  ) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    })
  }

  return (
    <div className="card">
      <h3 className="text-lg font-semibold text-gray-900 mb-6 flex items-center">
        <FileText className="h-5 w-5 mr-2 text-blue-600" />
        Log Interaction (Structured Form)
      </h3>

      <form onSubmit={handleSubmit} className="space-y-5">
        {/* HCP Name */}
        <div>
          <label htmlFor="hcp_name" className="block text-sm font-medium text-gray-700 mb-1">
            Healthcare Professional Name *
          </label>
          <div className="relative">
            <User className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
            <input
              type="text"
              id="hcp_name"
              name="hcp_name"
              value={formData.hcp_name}
              onChange={handleChange}
              required
              placeholder="Dr. John Smith"
              className="input-field pl-10"
            />
          </div>
        </div>

        {/* Specialty */}
        <div>
          <label htmlFor="specialty" className="block text-sm font-medium text-gray-700 mb-1">
            Medical Specialty
          </label>
          <input
            type="text"
            id="specialty"
            name="specialty"
            value={formData.specialty}
            onChange={handleChange}
            placeholder="Cardiology, Oncology, etc."
            className="input-field"
          />
        </div>

        {/* Date and Type Row */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Date */}
          <div>
            <label htmlFor="date" className="block text-sm font-medium text-gray-700 mb-1">
              Date of Interaction *
            </label>
            <div className="relative">
              <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="date"
                id="date"
                name="date"
                value={formData.date}
                onChange={handleChange}
                required
                className="input-field pl-10"
              />
            </div>
          </div>

          {/* Interaction Type */}
          <div>
            <label htmlFor="interaction_type" className="block text-sm font-medium text-gray-700 mb-1">
              Interaction Type *
            </label>
            <select
              id="interaction_type"
              name="interaction_type"
              value={formData.interaction_type}
              onChange={handleChange}
              required
              className="input-field"
            >
              <option value="meeting">In-Person Meeting</option>
              <option value="call">Phone Call</option>
              <option value="email">Email</option>
              <option value="conference">Conference/Event</option>
              <option value="other">Other</option>
            </select>
          </div>
        </div>

        {/* Notes */}
        <div>
          <label htmlFor="notes" className="block text-sm font-medium text-gray-700 mb-1">
            Interaction Notes *
          </label>
          <div className="relative">
            <MessageSquare className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
            <textarea
              id="notes"
              name="notes"
              value={formData.notes}
              onChange={handleChange}
              required
              rows={5}
              placeholder="Describe the interaction, topics discussed, outcomes, follow-up items, etc."
              className="input-field pl-10 resize-none"
            />
          </div>
        </div>

        {/* Submit Button */}
        <div className="pt-2">
          <button type="submit" className="btn-primary w-full flex items-center justify-center space-x-2">
            <FileText className="h-5 w-5" />
            <span>Log Interaction</span>
          </button>
        </div>
      </form>

      {/* Info Box */}
      <div className="mt-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
        <p className="text-sm text-blue-800">
          <strong>Tip:</strong> Try using the AI Chat Assistant instead! Just type something like 
          "Met with Dr. Smith today to discuss our new diabetes medication" and the AI will 
          automatically extract all the details.
        </p>
      </div>
    </div>
  )
}

export default StructuredForm
