import './Card.css';
import { getImagePath } from '../utils/paths';

export default function Card({ faculty, onSelect, disabled = false, isSelected = false }) {
  const handleButtonClick = () => {
    if (!disabled && onSelect) {
      onSelect(faculty.id);
    }
  };

  return (
    <div className={`card ${disabled ? 'disabled' : ''} ${isSelected ? 'selected' : ''}`}>
      <div className="card-photo">
        <img
          src={getImagePath(faculty.photo)}
          alt={faculty.name}
          onError={(e) => {
            e.target.src = getImagePath('/images/placeholder-avatar.jpg');
          }}
        />
      </div>

      <div className="card-content">
        <h3 className="card-name">{faculty.name}</h3>
        <p className="card-title">{faculty.title}</p>
        <p className="card-department">{faculty.department}</p>

        <div className="card-research">
          <h4>Research Areas</h4>
          <div className="research-tags">
            {faculty.researchAreas.map((area, index) => (
              <span key={index} className="research-tag">
                {area}
              </span>
            ))}
          </div>
        </div>

        <div className="card-publications">
          <h4>Key Publications</h4>
          <ul>
            {faculty.publications.slice(0, 1).map((pub, index) => (
              <li key={index}>{pub}</li>
            ))}
          </ul>
          {faculty.publications.length > 1 && (
            <p className="more-publications">
              +{faculty.publications.length - 1} more publications
            </p>
          )}
        </div>

        {faculty.website && (
          <div className="card-website">
            <a
              href={faculty.website}
              target="_blank"
              rel="noopener noreferrer"
              className="website-link"
              onClick={(e) => e.stopPropagation()}
            >
              🌐 Visit Faculty Page
            </a>
          </div>
        )}
      </div>

      <div className="card-footer">
        {!disabled && (
          <button
            className="select-button"
            onClick={handleButtonClick}
            type="button"
          >
            Choose This Faculty
          </button>
        )}
      </div>
    </div>
  );
}