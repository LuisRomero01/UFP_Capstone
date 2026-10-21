import '../Styles/SimpleButton.css'

import Button from 'react-bootstrap/Button'


interface SimpleButtonProps {
    onClick: () => void
    disabled?: boolean
}

function SimpleButton({onClick, disabled}: SimpleButtonProps) {
    return(
        <>
        <Button className='PredButt' variant='Secondary' onClick={onClick} disabled={disabled}>Predict</Button>
        </>
    );
}

export default SimpleButton;